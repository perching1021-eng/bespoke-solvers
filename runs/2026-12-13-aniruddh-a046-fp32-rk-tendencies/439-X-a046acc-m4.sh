#!/usr/bin/env bash
# A-046 slice 2 accuracy (run.noise 0.31): C1 base with both reciprocal keys AND momentum.tendency_fp32, branch 78a4d7d (see a046acc.inc). Untimed.
C1NOISE=0.31; C1OUT=a046-n031
. $HOME/bespoke-solvers/results/queue/a046acc.inc
conf_run C1-395b-tf
