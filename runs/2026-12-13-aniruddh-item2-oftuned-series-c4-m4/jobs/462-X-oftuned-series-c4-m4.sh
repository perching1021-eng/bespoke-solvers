#!/usr/bin/env bash
# External review ITEM 2: the tuned pimpleFoam 9-point series on m4 (body: oftuned-series.inc, shipped to results/oftuned/). Tuned config
# chosen by the pre-registered rule from the accuracy runs (lab-4 job 457; judge results/oftuned/judge.py): C4 = D* + pFinal relTol 0.05: the S1 (A-009 precedent) selection.
MACHINE=aniruddh-lab-12900k-4; O=$HOME/bespoke-solvers/results/oftuned-series-c4-m4
TID="C4 = D* + pFinal relTol 0.05: the S1 (A-009 precedent) selection"; TSET="system/fvSolution:solvers/pFinal/relTol=0.05"; TDN="4=2 1 2,2=1 1 2"
. $HOME/bespoke-solvers/results/oftuned/oftuned-series.inc
