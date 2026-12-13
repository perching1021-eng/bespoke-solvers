#!/usr/bin/env bash
# A-049 accuracy on lab-2 (run.noise 0.29): C1 base with momentum.reciprocal=true, branch 3ce2381 (see a049.inc). Untimed.
C1NOISE=0.29; C1OUT=a049-n029
. $HOME/bespoke-solvers/results/queue/a049.inc
conf_run C1-395b-rcp
