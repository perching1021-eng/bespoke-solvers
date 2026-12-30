#!/bin/zsh
R=REPO; P=$R/results/a081; C=$R/cases/counterflow2d/openfoam/spec/counterFlowFlame2D/constant; G=$R/results/o033/gri; N=$P/src/solvers/counterflow2d/config
one() { # chem nx ny snapshots who
  local d=$P/full/$1-$2x$3/$5 a; mkdir -p $d; local e=$P/b/counterflow2d; [ $5 = old ] && e=$R/build-cf2d/counterflow2d; [ $5 = nudge ] && { e=$P/exp/b/counterflow2d; export A081_DT=1.1e-6; }
  if [ $1 = gri ]; then a=($N/one-reaction.ini $N/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI); else a=($N/one-reaction.ini reactions=$C/reactions thermo=$C/thermo.compressibleGas); fi
  mpirun --oversubscribe -np 8 $e $a nx=$2 ny=$3 "snapshots=$4" out=$d/out elements=1 report_every=1 > $d/log 2>&1 < /dev/null || echo "FAILED $*"
  unset A081_DT; echo "$1 $2x$3 $5: $(grep '^END' $d/log | grep -oE 'steps [0-9]+|largest mass error.*' | tr '\n' ' ')"
}
T="0.02 0.05 0.1 0.2 0.3 0.5"
for w in old new nudge; do one one 100 40 "$T" $w; one one 200 80 "$T" $w; done
for w in old new; do one gri 100 40 "$T" $w; one gri 200 80 "$T" $w; done
for w in old new; do one one 400 160 "0.02 0.05 0.1" $w; done
for w in old new; do one one 800 320 "0.02" $w; done
echo ALL DONE
