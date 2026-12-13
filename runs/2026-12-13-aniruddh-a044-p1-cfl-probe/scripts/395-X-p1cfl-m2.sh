#!/usr/bin/env bash
# A-044 probe P-1 on lab-2 (run.noise 0.29): C1 base at CFL 1.2 then 1.4, main a674e2a (see p1cfl.inc). Untimed.
C1NOISE=0.29; C1OUT=p1cfl-n029
. $HOME/bespoke-solvers/results/queue/p1cfl.inc
conf_run C1-395b-cfl12
conf_run C1-395b-cfl14
