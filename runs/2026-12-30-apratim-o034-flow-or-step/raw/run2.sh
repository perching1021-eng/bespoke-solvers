#!/bin/zsh
# run.sh N T_END NAME [KEY=VALUE solver settings]; O34_* from the environment
R=REPO; P=$R/results/o034; C=$R/cases/counterflow2d/openfoam/spec/counterFlowFlame2D/constant
n=$1 t=$2 w=$3; shift 3; d=$P/runs/$n; mkdir -p $d
O34_IN=$d/$w.in O34_DUMP=$d/$w.bin O34_OUT=$d/$w.steps mpirun --oversubscribe -np 8 $P/b2/counterflow2d $P/src/solvers/counterflow2d/config/one-reaction.ini reactions=$C/reactions thermo=$C/thermo.compressibleGas nx=$n ny=$((n*2/5)) "snapshots=$t" report_every=1 $@ > $d/$w.log 2>&1 < /dev/null || echo "FAILED $n $w: $(tail -2 $d/$w.log)"
echo "$n $w $(grep -oE 'END steps [0-9]+|wall [0-9.]+|largest mass error.*' $d/$w.log | tr '\n' ' ')"
