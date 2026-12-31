#!/bin/zsh
# O-037 step 1: one reaction, settings and snapshot times of the scored runs; frozen solver against the new first step. Trials, never scored.
P=$REPO/results/o037; cd $P
go() { local d=runs/$1-$2; [ -e $d/done ] && return; mkdir -p $d; local T=$P/$1/solvers/counterflow2d
  mpirun --oversubscribe -np 8 $P/b-$1/counterflow2d $T/config/one-reaction.ini reactions=$T/tests/data/one-reaction/reactions thermo=$T/tests/data/one-reaction/thermo nx=$3 ny=$4 elements=1 report_every=1 out=$P/$d/out > $d/log 2>&1 < /dev/null && touch $d/done || echo "FAILED $d"
  echo "$d $(date +%H:%M) $(grep '^END' $d/log | cut -c1-400)"; }
go frozen 400 400 160; go first 400 400 160
go first 800 800 320; go frozen 800 800 320
echo LONG DONE
