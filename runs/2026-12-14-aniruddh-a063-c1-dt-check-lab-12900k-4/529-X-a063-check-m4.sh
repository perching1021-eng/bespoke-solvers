#!/usr/bin/env bash
# A-063 batch C check at f60a486b03: full ctest (-Werror) on the branch and pre (branch tests on main 70a808a3ba's sources: m3-cfl and outputs must
# fail there); restart.bin branch vs main on D1 40 steps (v9 keys: adaptive dt, expected to DIFFER (C1); default keys); then the C1
# dt prediction: one step from the D1 v9 field (lab-2 v9conf D1-395b-spin1, t 5448.478, dt0 0.25458198042401908) with the v9 keys
# at np 1 and 4: desk (numpy) C1a CFL 1.077728385275190 -> dt 0.236220910483872; main 0.998202670585449 -> 0.255040371986488
mkdir -p results/a063; cp -f results/a061/check.sh results/a063/check.sh
TAG=a063 BR=aniruddh/A-063-batch-c-numerics C=f60a486b03 MAIN=70a808a3ba bash results/a063/check.sh
. results/deps/env.sh
R=$HOME/bespoke-solvers; O=$R/results/a063-check; F=$R/results/a063/v9field
V9="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set time.cfl=1.0 --set momentum.reciprocal=true --set projection.reciprocal=true --set momentum.tendency_fp32=true --set momentum.fused_stage=true --set run.dims=auto"
echo "== C1 dt prediction $(date -u +%FT%TZ)"
for b in a063 main-a063; do for np in 1 4; do
  out=$O/dt1-$b-np$np; rm -rf $out
  OMP_NUM_THREADS=1 timeout 600 mpirun -n $np --map-by pe-list=0,1,2,3:ordered $R/results/build-$b/channel395 -grid $F/grid-d1b.dat -les 1 $V9 \
    -init restart:$F/restart.bin -steps 1 -warmup 0 -stats 1000000000 -log 1 -save 1000000000 -out $out > $out.stdout 2>&1 || echo "dt1 $b np$np rc=$?"
  python3 -c "import json,sys; r=json.load(open('$out/run.json'))['results']; print('$b np$np dt step 1: %.15f'%r['dt_min'])" 2>&1 | tail -1
done; done
echo "== end $(date -u +%FT%TZ)"
