#!/usr/bin/env bash
# A-029 (scorecard v5) step 0 on lab-4, untimed: build main 4a55a18 + ctest; auto picks (node alpha/beta) at the 9 timing points.
BUNDLE=a029-m4.bundle; O=$HOME/bespoke-solvers/results/a029s0-m4
. $HOME/bespoke-solvers/results/a025/jobs/a029-step0.inc
waitidle
timingpicks $R/results/wt-a025/results/bench/perf-aniruddh-lab-12900k-4-m60x76x90-mgf2m/grids
echo "end $(date -u +%FT%TZ)"
