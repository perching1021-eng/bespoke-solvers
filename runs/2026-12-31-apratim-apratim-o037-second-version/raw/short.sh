#!/bin/zsh
# short.sh name build nx ny t_end [key=value ...]: one reaction, a short trial run
P=$REPO/results/o037; cd $P; T=$P/$2/solvers/counterflow2d; d=runs/$1; mkdir -p $d
mpirun --oversubscribe -np 4 $P/b-$2/counterflow2d $T/config/one-reaction.ini reactions=$T/tests/data/one-reaction/reactions thermo=$T/tests/data/one-reaction/thermo nx=$3 ny=$4 elements=1 report_every=1 "snapshots=$5" out=$P/$d/out ${@:6} > $d/log 2>&1 < /dev/null || echo FAILED
grep '^END' $d/log | sed 's/.*steps/steps/;s/ranks.*largest/largest/'
