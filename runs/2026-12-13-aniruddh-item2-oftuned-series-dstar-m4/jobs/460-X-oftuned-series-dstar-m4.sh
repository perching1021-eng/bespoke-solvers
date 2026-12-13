#!/usr/bin/env bash
# External review ITEM 2: the tuned pimpleFoam 9-point series on m4 (body: oftuned-series.inc, shipped to results/oftuned/). Tuned config
# chosen by the pre-registered rule from the accuracy runs (lab-4 job 457; judge results/oftuned/judge.py): Dstar (2 1 2)/(1 1 2), decomposition only: the primary rule's fallback (no C4-C9 passed).
MACHINE=aniruddh-lab-12900k-4; O=$HOME/bespoke-solvers/results/oftuned-series-dstar-m4
TID="Dstar (2 1 2)/(1 1 2), decomposition only: the primary rule's fallback (no C4-C9 passed)"; TSET=""; TDN="4=2 1 2,2=1 1 2"
. $HOME/bespoke-solvers/results/oftuned/oftuned-series.inc
