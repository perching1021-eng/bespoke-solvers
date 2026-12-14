#!/usr/bin/env bash
# v9 attempt 2, Phase A, POWER arms P2 + P3 on lab-4 (P1 ran in job 501; its loop stopped after one arm: mpirun read the arm list on stdin)
MACHINE=aniruddh-lab-12900k-4; O=$HOME/bespoke-solvers/results/v9a2-phaseA-m4; SIZE=stock; NP=4
ARMS="P2|COOL_EACH=1
P3|PRE_BURN=60"
. $HOME/bespoke-solvers/results/queue/phaseA.inc
