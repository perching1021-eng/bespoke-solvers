#!/bin/zsh
# O-037 step 2: v2 = #271 + #267 + #276 + absolute stop + two all-reduces. first = 08a2fbcc + #271.
P=$REPO/results/o037; G=$REPO/results/o033/gri; cd $P
while ! grep -q "LONG DONE" long.txt; do sleep 5; done
go() { # name code binary mesh chemistry ranks settings...
  local d=runs/$1 c=$2 e=$3 nx=${4%x*} ny=${4#*x} chem=$5 np=$6; shift 6; [ -e $d/done ] && return; mkdir -p $d; local T=$P/$c/solvers/counterflow2d a
  a=($T/config/one-reaction.ini reactions=$T/tests/data/one-reaction/reactions thermo=$T/tests/data/one-reaction/thermo); [ $chem = gri ] && a=($T/config/one-reaction.ini $T/config/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI)
  mpirun --oversubscribe -np $np $P/$e/counterflow2d $a nx=$nx ny=$ny elements=1 report_every=1 out=$P/$d/out $@ > $d/log 2>&1 < /dev/null && touch $d/done || echo "FAILED $d $(tail -1 $d/log | cut -c1-120)"
  echo "$d $(date +%H:%M) $(grep '^END' $d/log | cut -c1-300)"; }
go v2-400 v2 b-v2 400x160 one 8
for m in 100x40 200x80; do for ch in one gri; do for c in frozen first v2; do go $c-$ch-$m $c b-$c $m $ch 8; done; done; done
go v2-800 v2 b-v2 800x320 one 8
# the same bits without the absolute stop? 17 digits
same() { local a=runs/bits-first-$1 b=runs/bits-v2-$1; echo "bits $1: $(diff -rq $a/out $b/out > /dev/null && echo files same || echo files DIFFERENT), $(diff <(grep ' its ' $a/log | sed 's/ chem .*//') <(grep ' its ' $b/log | sed 's/ chem .*//') > /dev/null && echo step lines same || echo step lines DIFFERENT) ($(grep -c ' its ' $b/log))"; }
for x in "one 1" "one 4" "one 6" "one 8" "gri 4" "gri 8"; do y=(${=x}); n=$y[1]-$y[2]; s=0.5; [ $y[1] = gri ] && s=0.1
  go bits-first-$n first d17/b-first 100x40 $y[1] $y[2] snapshots=$s; go bits-v2-$n v2 d17/b-v2 100x40 $y[1] $y[2] snapshots=$s pressure_abs=0; same $n; done
echo STEP2 DONE
