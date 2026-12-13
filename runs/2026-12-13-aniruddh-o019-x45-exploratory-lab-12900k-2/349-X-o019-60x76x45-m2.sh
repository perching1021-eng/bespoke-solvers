#!/usr/bin/env bash
# O-019 exploratory (Aniruddh's middle-path decision, optional run; pre-registered in the O-019 note): ours on 60x76x45 from laminar, build-o019
# (main 4ce3d82 + face-variance statistics, built by job 348), 43000 steps, stats from 27000 every 7, cfl 1, defaults, np 3 on P-cores 5-7. Untimed.
O=$HOME/bespoke-solvers/results/o019x45
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
B=$R/results/build-o019; W=$R/results/wt-o019
git -C $W log --oneline -1 | tee $O/commit.txt
python3 $W/solvers/channel395/tools/make_grid.py --nx 60 --ny 76 --nz 45 -o $O/grid-60x76x45.dat > /dev/null
echo "== start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
OMP_NUM_THREADS=1 mpirun -n 3 --map-by pe-list=5,6,7:ordered $B/channel395 -grid $O/grid-60x76x45.dat --set time.cfl=1.0 -init laminar \
  -steps 43000 -stats 27000 -every 7 -log 250 -save 43000 -out $O/x45 > $O/x45.stdout 2>&1
echo "x45 rc=$? $(cat $O/x45/restart.txt 2>/dev/null)"
grep -h "^# averaging" $O/x45/profile.csv
echo "end $(date -u +%FT%TZ)"
