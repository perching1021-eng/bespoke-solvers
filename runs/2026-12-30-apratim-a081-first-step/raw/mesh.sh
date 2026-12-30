#!/bin/zsh
R=REPO; P=$R/results/a081; C=$R/cases/counterflow2d/openfoam/spec/counterFlowFlame2D/constant; N=$P/src/solvers/counterflow2d/config
for n in 100 200 400 800; do for c in D1e-6 F0.125 F0.03125; do [ $n = 800 -a $c = F0.03125 ] && continue; d=$P/mesh/$n/$c; mkdir -p $d
  [ $c[1] = D ] && export A081_DT=${c#D} || export A081_F=${c#F}
  mpirun --oversubscribe -np 8 $P/exp/b/counterflow2d $N/one-reaction.ini reactions=$C/reactions thermo=$C/thermo.compressibleGas nx=$n ny=$((n*2/5)) "snapshots=0.002 0.005 0.01 0.02 0.05 0.1" out=$d/out report_every=1 > $d/log 2>&1 < /dev/null || echo FAILED $n $c
  unset A081_DT A081_F; echo "$n $c $(grep -oE 'END steps [0-9]+|wall [0-9.]+|largest mass error.*' $d/log | tr '\n' ' ')"
done; done; echo MESH DONE
