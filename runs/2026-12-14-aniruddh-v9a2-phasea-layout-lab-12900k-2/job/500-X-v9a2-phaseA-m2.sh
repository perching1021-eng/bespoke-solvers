#!/usr/bin/env bash
# v9 attempt 2, Phase A, LAYOUT arms on lab-2: ours x4 np 1, 10 repeats, per-repeat cool-down + load wait in every arm (see phaseA.inc)
MACHINE=aniruddh-lab-12900k-2; O=$HOME/bespoke-solvers/results/v9a2-phaseA-m2; SIZE=x4; NP=1
ARMS="A1|COOL_EACH=1
A2|COOL_EACH=1 RUN_PREFIX=setarch+x86_64+-R
A3|COOL_EACH=1 RUN_PREFIX=python3+bench/nothp.py"
. $HOME/bespoke-solvers/results/queue/phaseA.inc
