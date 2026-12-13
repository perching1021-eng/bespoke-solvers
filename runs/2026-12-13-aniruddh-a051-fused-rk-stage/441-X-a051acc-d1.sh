#!/usr/bin/env bash
# A-051 accuracy (run.noise 0.30): C1 base with both reciprocal keys, momentum.tendency_fp32 AND momentum.fused_stage, branch c80c439 (see a051acc.inc). Untimed.
C1NOISE=0.30; C1OUT=a051-n030
. $HOME/bespoke-solvers/results/queue/a051acc.inc
conf_run C1-395b-tffu
