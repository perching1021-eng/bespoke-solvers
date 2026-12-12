#!/usr/bin/env bash
# A-012: cycles per solve and F against mesh size (the projection's exponent): test_mg bench (cold solves to 1e-3 / 1e-6, several cycle
# types, vs FFT) on 40x50x60, 60x76x90, x4 = 120x76x180 (box 8x2x4) and x16 = 240x76x360 (box 16x2x8), np 1 and 5, one rank per P-core.
# Uses the build of job 272 (results/build-a012, commit in results/a012-guess/commit.txt).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a012-trend; mkdir -p $O; PIN="--bind-to core --map-by core"; B=$R/results/build-a012; W=$R/results/wt-a012
git -C $W log --oneline -1 | tee $O/commit.txt
cd $W/solvers/channel395
python3 tools/make_grid.py --nx 40 --ny 50 --nz 60 -o $O/g40x50x60.dat > /dev/null
python3 tools/make_grid.py --nx 60 --ny 76 --nz 90 -o $O/g60x76x90.dat > /dev/null
python3 tools/make_grid.py --nx 120 --ny 76 --nz 180 --lx 8 --lz 4 -o $O/gx4.dat > /dev/null
python3 tools/make_grid.py --nx 240 --ny 76 --nz 360 --lx 16 --lz 8 -o $O/gx16.dat > /dev/null
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
waitidle
for g in g40x50x60 g60x76x90 gx4 gx16; do for np in 1 5; do
  echo "== bench $g np $np $(date -u +%T)"; OMP_NUM_THREADS=1 timeout 1200 mpirun -n $np $PIN $B/test_mg $O/$g.dat 1,1,$np bench 2>&1 | grep -E "^bench|^ranks|^(PASS|FAIL) "
done; done
echo "end $(date -u +%FT%TZ)"
