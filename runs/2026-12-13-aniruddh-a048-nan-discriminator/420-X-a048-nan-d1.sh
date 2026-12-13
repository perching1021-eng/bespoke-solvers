#!/usr/bin/env bash
# A-048 follow-up (untimed, ~6 min): job 406's refined C2-AMD run (60x76x60, CFL 1.0, run.noise 0.30) went NaN between t 644 and 855
# (steps 3000-4000) and the solver ran on with NaN. Written before this runs (17:1x UTC): if the cause is the time step (explicit
# diffusion with AMD's larger nu_t: the adaptive dt is convective only), then CFL 1.0 diverges again here (another machine) and
# CFL 0.5 does not; if CFL 0.5 also diverges, suspect the implementation. Build: results/build-a048c-c (50004b4, job 405, -Werror).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a048-nan-d1; mkdir -p $O; B=$R/results/build-a048c-c
git -C results/wt-a048c log --oneline -1 | cut -c1-80 | tee $O/commit.txt
python3 results/wt-a048c/solvers/channel395/tools/make_grid.py --nx 60 --ny 76 --nz 60 -o $O/grid-c2r.dat > /dev/null
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
one() { local tag=$1 cfl=$2 st=$3 lg=$4; shift 4
  OMP_NUM_THREADS=1 mpirun -n 4 --map-by pe-list=0,1,2,3:ordered $B/channel395 -grid $O/grid-c2r.dat -init laminar --set time.cfl=$cfl \
    --set run.noise=0.30 $KEYS "$@" -steps $st -stats 1000000000 -log $lg -save 1000000000 -out $O/$tag > $O/$tag.stdout 2>&1
  echo "$tag: rc=$? last finite: $(grep -E 'INFO \] +[0-9]+ ' $O/$tag.stdout | grep -v nan | tail -n 1 | cut -c24-120) | first NaN: $(grep -E 'INFO \] +[0-9]+ ' $O/$tag.stdout | grep -m1 nan | cut -c24-80)"; }
one amd-cfl1 1.0 6000 100 --set sgs.model=amd
one amd-cfl05 0.5 12000 200 --set sgs.model=amd
one wale-cfl1 1.0 6000 500
echo "end $(date -u +%FT%TZ)"
