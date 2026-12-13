#!/usr/bin/env bash
# A-036 scorecard v7 timing on d1 (see a037-perf.inc). Queue only after orch checks step 0.
MACHINE=aniruddh-lab-12900k; SERIES=0.96316; O=$HOME/bespoke-solvers/results/a037perf-d1
. $HOME/bespoke-solvers/results/a025/jobs/a037-perf.inc
