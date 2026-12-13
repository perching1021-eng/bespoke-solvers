#!/usr/bin/env bash
# A-033 (scorecard v6) step 0 on d1, untimed: build main 4ce3d82 + ctest; auto picks (node alpha/beta) at the 9 timing points and the gate
# sizes; h590 gate: identity v5 vs v6 on its configuration (1x1x5 explicit, o014h590/s1 restart, Ubulk 0.21907, 100 steps) and its pick.
BUNDLE=a033.bundle; O=$HOME/bespoke-solvers/results/a033s0-d1
. $HOME/bespoke-solvers/results/a025/jobs/a033-step0.inc
waitidle
timingpicks $R/results/wt-a025/results/bench/perf-aniruddh-lab-12900k-m60x76x90-mgf2m/grids
ident h590 5 0,1,2,3,4 $R/results/o014h590/grid-590-g60.dat $R/results/o014h590/s1/restart.bin --set run.dims=1,5 --set case.Ubulk=0.21907
pick h590-n5 5 $R/results/o014h590/grid-590-g60.dat --set case.Ubulk=0.21907
python3 results/wt-a033/solvers/channel395/tools/make_grid.py --nx 60 --ny 76 --nz 90 -o $O/g-60x76x90.dat > /dev/null
pick acc-n3 3 $O/g-60x76x90.dat
echo "end $(date -u +%FT%TZ)"
