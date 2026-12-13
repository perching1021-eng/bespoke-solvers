#!/usr/bin/env bash
# External review ITEM 2: the tuned pimpleFoam 9-point series on d1 (body: oftuned-series.inc, shipped to results/oftuned/). Tuned config
# chosen by the pre-registered rule from the accuracy runs (lab-4 job 457; judge results/oftuned/judge.py): C8 = D* + nCorrectors 1: the S2 (point estimate) selection.
MACHINE=aniruddh-lab-12900k; O=$HOME/bespoke-solvers/results/oftuned-series-c8-d1
TID="C8 = D* + nCorrectors 1: the S2 (point estimate) selection"; TSET="system/fvSolution:PIMPLE/nCorrectors=1"; TDN="4=2 1 2,2=1 1 2"
. $HOME/bespoke-solvers/results/oftuned/oftuned-series.inc
