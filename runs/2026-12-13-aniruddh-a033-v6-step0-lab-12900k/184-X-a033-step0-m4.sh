#!/usr/bin/env bash
# A-033 (scorecard v6) step 0 on lab-4, untimed: build main 4ce3d82 + ctest; auto picks (node alpha/beta) at the 9 timing points and the
# gate sizes (acc 60x76x90 np 3, ref2/h590 90x114x135 np 5; grids from make_grid.py, picks depend on sizes only).
BUNDLE=a033.bundle; O=$HOME/bespoke-solvers/results/a033s0-m4
. $HOME/bespoke-solvers/results/a025/jobs/a033-step0.inc
waitidle
timingpicks $R/results/wt-a025/results/bench/perf-aniruddh-lab-12900k-4-m60x76x90-mgf2m/grids
python3 results/wt-a033/solvers/channel395/tools/make_grid.py --nx 60 --ny 76 --nz 90 -o $O/g-60x76x90.dat > /dev/null
python3 results/wt-a033/solvers/channel395/tools/make_grid.py --nx 90 --ny 114 --nz 135 -o $O/g-90x114x135.dat > /dev/null
pick acc-n3 3 $O/g-60x76x90.dat
pick ref2-n5 5 $O/g-90x114x135.dat
echo "end $(date -u +%FT%TZ)"
