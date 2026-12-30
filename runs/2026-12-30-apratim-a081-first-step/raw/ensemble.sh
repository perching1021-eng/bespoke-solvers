#!/bin/zsh
# 400x160, one reaction, to 0.02 s: many first steps, fixed (D, seconds) or as a fraction of the explicit limit (F)
R=REPO; P=$R/results/a081; C=$R/cases/counterflow2d/openfoam/spec/counterFlowFlame2D/constant; N=$P/src/solvers/counterflow2d/config
while ! grep -q 'ALL DONE' $P/full.txt; do sleep 3; done
for c in D1e-6 D0.9e-6 D1.1e-6 D0.5e-6 D2e-6 D0.231e-6 F0.03125 F0.0625 F0.1 F0.125 F0.15 F0.25 F0.5; do d=$P/ens/$c; mkdir -p $d
  [ $c[1] = D ] && export A081_DT=${c#D} || export A081_F=${c#F}
  mpirun --oversubscribe -np 8 $P/exp/b/counterflow2d $N/one-reaction.ini reactions=$C/reactions thermo=$C/thermo.compressibleGas nx=400 ny=160 "snapshots=0.005 0.01 0.02" out=$d/out report_every=1 > $d/log 2>&1 < /dev/null || echo FAILED $c
  unset A081_DT A081_F; echo "$c $(grep -oE 'END steps [0-9]+|largest mass error.*' $d/log | tr '\n' ' ')"
done; echo ENS DONE
