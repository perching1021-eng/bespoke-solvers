#!/usr/bin/env bash
# A-052 accuracy (run.noise 0.31): C1 base, all four momentum/projection keys AND poisson.mg_pre=1 (V(1,1)x2), branch c80c439 (see a052acc.inc). Untimed.
C1NOISE=0.31; C1OUT=a052-n031
. $HOME/bespoke-solvers/results/queue/a052acc.inc
conf_run C1-395b-tf11
