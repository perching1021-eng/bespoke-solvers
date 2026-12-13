#!/usr/bin/env bash
# A-045 accuracy on lab-2 (run.noise 0.29): C1 base with time.pressure_stages=13, branch b61af7b (see a045.inc). Untimed.
C1NOISE=0.29; C1OUT=a045-n029
. $HOME/bespoke-solvers/results/queue/a045.inc
conf_run C1-395b-ps13
