#!/usr/bin/env bash
# v9 attempt 2, Phase A, POWER arms on lab-4: ours stock np 4, 10 repeats (see phaseA.inc)
MACHINE=aniruddh-lab-12900k-4; O=$HOME/bespoke-solvers/results/v9a2-phaseA-m4; SIZE=stock; NP=4
ARMS="P1|COOL_EACH=0
P2|COOL_EACH=1
P3|PRE_BURN=60"
. $HOME/bespoke-solvers/results/queue/phaseA.inc
