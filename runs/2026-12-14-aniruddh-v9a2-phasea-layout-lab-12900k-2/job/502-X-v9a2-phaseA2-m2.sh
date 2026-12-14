#!/usr/bin/env bash
# v9 attempt 2, Phase A, LAYOUT arms A2 + A3 on lab-2 (A1 ran in job 500; its loop stopped after one arm: mpirun read the arm list on stdin)
MACHINE=aniruddh-lab-12900k-2; O=$HOME/bespoke-solvers/results/v9a2-phaseA-m2; SIZE=x4; NP=1
ARMS="A2|COOL_EACH=1 RUN_PREFIX=setarch+x86_64+-R
A3|COOL_EACH=1 RUN_PREFIX=python3+bench/nothp.py"
. $HOME/bespoke-solvers/results/queue/phaseA.inc
