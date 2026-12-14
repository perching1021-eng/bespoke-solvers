#!/usr/bin/env bash
# v9 attempt 2, PHASE B on lab-2: the final re-time of every series of both codes with Phase A's fixes (prereg results/v9a2/prereg-phaseB.md,
# sent to orch before this was queued). Harness = #184 as merged, d44f198c (patch md5 below). Card: scorecard-v9-d1-levers-ofhyg-a2.
MACHINE=aniruddh-lab-12900k-2; O=$HOME/bespoke-solvers/results/v9a2-phaseB-m2
FIX="RUN_PREFIX=setarch+x86_64+-R PRE_BURN=60"; PATCH_MD5=c4fd5ca3dbb850402d2b83cb7a77ff0c; NP8=1
. $HOME/bespoke-solvers/results/queue/phaseB.inc
