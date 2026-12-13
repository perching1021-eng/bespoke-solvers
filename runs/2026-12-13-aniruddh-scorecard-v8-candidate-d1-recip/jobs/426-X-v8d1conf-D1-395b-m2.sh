#!/usr/bin/env bash
# Scorecard v8 candidate D1 + momentum.reciprocal: confirmation realisation D1-395b on lab-2 (see v8d1conf.inc). Untimed.
# Re-queue of job 421, which stopped at the tree check before any run (lab-2 lacked 3ce2381; the include now fetches a049.bundle first).
. $HOME/bespoke-solvers/results/queue/v8d1conf.inc
conf_run D1-395b
