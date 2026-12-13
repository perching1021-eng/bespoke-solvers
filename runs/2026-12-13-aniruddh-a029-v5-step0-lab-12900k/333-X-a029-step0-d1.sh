#!/usr/bin/env bash
# A-029 (scorecard v5) step 0 on d1, untimed: build main 4a55a18 + ctest; auto picks (node alpha/beta) at the 9 timing points;
# h590 gate: identity v4 vs v5 on its configuration (1x1x5 explicit, o014h590/s1 restart, Ubulk 0.21907, 100 steps) and the auto pick there.
BUNDLE=a029-d1.bundle; O=$HOME/bespoke-solvers/results/a029s0-d1
. $HOME/bespoke-solvers/results/a025/jobs/a029-step0.inc
waitidle
timingpicks $R/results/wt-a025/results/bench/perf-aniruddh-lab-12900k-m60x76x90-mgf2m/grids
ident h590 5 0,1,2,3,4 $R/results/o014h590/grid-590-g60.dat $R/results/o014h590/s1/restart.bin --set run.dims=1,5 --set case.Ubulk=0.21907
pick h590-n5 5 $R/results/o014h590/grid-590-g60.dat --set case.Ubulk=0.21907
echo "end $(date -u +%FT%TZ)"
