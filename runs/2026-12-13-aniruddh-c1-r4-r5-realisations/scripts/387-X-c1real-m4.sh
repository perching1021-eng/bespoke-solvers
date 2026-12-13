#!/usr/bin/env bash
# C1 robustness, realisation c1-r5 (run.noise 0.28) on main d5b3e50: C1-395b then C1-395r (see c1real.inc). Untimed.
C1NOISE=0.28; C1OUT=c1-r5
. $HOME/bespoke-solvers/results/queue/c1real.inc
conf_run C1-395b
conf_run C1-395r
