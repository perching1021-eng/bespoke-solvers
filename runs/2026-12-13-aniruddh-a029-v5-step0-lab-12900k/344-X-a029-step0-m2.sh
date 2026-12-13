#!/usr/bin/env bash
# A-029 (scorecard v5) step 0 on lab-2, untimed: build main 4a55a18 + ctest; acc and ref2 gates: identity v4 vs v5 on their configurations
# (acc 60x76x90 np 3 1x1x3 from o016/in/restart.bin; ref2 90x114x135 np 5 1x1x5 from o014ref2/s1; 100 steps) and the auto picks there.
BUNDLE=a029-d1.bundle; O=$HOME/bespoke-solvers/results/a029s0-m2
. $HOME/bespoke-solvers/results/a025/jobs/a029-step0.inc
waitidle
ident acc 3 5,6,7 $R/results/o016/in/grid-60x76x90.dat $R/results/o016/in/restart.bin --set run.dims=1,3
ident ref2 5 0,1,2,3,4 $R/results/o014ref2/grid-90x114x135.dat $R/results/o014ref2/s1/restart.bin --set run.dims=1,5
pick acc-n3 3 $R/results/o016/in/grid-60x76x90.dat
pick ref2-n5 5 $R/results/o014ref2/grid-90x114x135.dat
echo "end $(date -u +%FT%TZ)"
