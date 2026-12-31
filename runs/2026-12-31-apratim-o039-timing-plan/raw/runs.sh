#!/bin/zsh
# O-039: is the top of the stack v2 plus the chemistry of O-038 and nothing else?
R=/Users/claude/bespoke-solvers/results; G=$R/o033/gri; T=$R/o039/src/solvers/counterflow2d; cd $R/o039
go() { # name binary mesh chemistry ranks settings...
  local d=run/$1 e=$2 nx=${3%x*} ny=${3#*x} chem=$4 np=$5 a; shift 5; [ -e $d/done ] && return; mkdir -p $d
  a=($T/config/one-reaction.ini reactions=$T/tests/data/one-reaction/reactions thermo=$T/tests/data/one-reaction/thermo); [ $chem = gri ] && a=($T/config/one-reaction.ini $T/config/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI)
  mpirun --oversubscribe -np $np $e/counterflow2d $a nx=$nx ny=$ny elements=1 report_every=1 out=$PWD/$d/out $@ > $d/log 2>&1 < /dev/null && touch $d/done || echo "FAILED $d $(tail -1 $d/log | cut -c1-120)"
  echo "$d $(date +%H:%M) $(grep '^END' $d/log | cut -c1-260)"; }
same() { local a=run/bits-v2-$1 b=run/bits-top-$1; echo "bits $1: $(diff -rq $a/out $b/out > /dev/null && echo files same || echo files DIFFERENT) ($(find $b/out -type f | wc -l | tr -d ' ') files), $(diff <(grep ' its ' $a/log | sed 's/ chem .*//') <(grep ' its ' $b/log | sed 's/ chem .*//') > /dev/null && echo step lines same || echo step lines DIFFERENT) ($(grep -c ' its ' $b/log))"; }
for x in "one 1" "one 8" "gri 8"; do y=(${=x}); n=$y[1]-$y[2]; s=0.5; [ $y[1] = gri ] && s=0.1
  go bits-v2-$n ../o037/d17/b-v2b 100x40 $y[1] $y[2] snapshots=$s; go bits-top-$n d17/b-f64 100x40 $y[1] $y[2] snapshots=$s; same $n; done
for m in 100x40 200x80; do go f32-one-$m b-f32 $m one 8; go f32-gri-$m b-f32 $m gri 8; done
echo RUNS DONE
