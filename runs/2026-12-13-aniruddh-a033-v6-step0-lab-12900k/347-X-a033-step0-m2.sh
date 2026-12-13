#!/usr/bin/env bash
# A-033 (scorecard v6) step 0 on lab-2, untimed: build main 4ce3d82 + ctest; acc and ref2 gates: identity v5 vs v6 on their configurations
# (acc 60x76x90 np 3 1x1x3 from o016/in/restart.bin; ref2 90x114x135 np 5 1x1x5 from o014ref2/s1; 100 steps), v6 defaults vs v6 with the
# four new keys off (acc), and the auto picks there.
BUNDLE=a033.bundle; O=$HOME/bespoke-solvers/results/a033s0-m2
. $HOME/bespoke-solvers/results/a025/jobs/a033-step0.inc
waitidle
ident acc 3 5,6,7 $R/results/o016/in/grid-60x76x90.dat $R/results/o016/in/restart.bin --set run.dims=1,3
keysoff acc 3 5,6,7 $R/results/o016/in/grid-60x76x90.dat $R/results/o016/in/restart.bin --set run.dims=1,3
ident ref2 5 0,1,2,3,4 $R/results/o014ref2/grid-90x114x135.dat $R/results/o014ref2/s1/restart.bin --set run.dims=1,5
pick acc-n3 3 $R/results/o016/in/grid-60x76x90.dat
pick ref2-n5 5 $R/results/o014ref2/grid-90x114x135.dat
echo "end $(date -u +%FT%TZ)"
