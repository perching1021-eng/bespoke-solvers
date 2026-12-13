#!/usr/bin/env bash
# O-020 realisation on lab-2 (run.noise 0.29, pre-registered) on main a674e2a: D1-395b (60x50x48) then D1-395r (90x76x72); see o020.inc. Untimed.
C1NOISE=0.29; C1OUT=o020-n029
. $HOME/bespoke-solvers/results/queue/o020.inc
conf_run D1-395b
conf_run D1-395r
