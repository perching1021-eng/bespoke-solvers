#!/usr/bin/env bash
# A-050 accuracy (run.noise 0.29): C1 base with momentum.reciprocal AND projection.reciprocal, branch 19090ea (see a050acc.inc). Untimed.
C1NOISE=0.29; C1OUT=a050-n029
. $HOME/bespoke-solvers/results/queue/a050acc.inc
conf_run C1-395b-both
