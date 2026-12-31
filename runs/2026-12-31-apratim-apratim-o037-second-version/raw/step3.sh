#!/bin/zsh
# O-037 step 3 (orch, 31 Dec): v2b = 08a2fbcc + #267 + #276 + absolute stop + two all-reduces, WITHOUT the first step of #271. Against frozen.
P=$REPO/results/o037; G=$REPO/results/o033/gri; cd $P
while ! grep -q "STEP2 DONE" step2.txt; do sleep 5; done
eval "$(sed -n '/^go()/,/^  echo/p' step2.sh)"
for m in 100x40 200x80; do for ch in one gri; do go v2b-$ch-$m v2 b-v2b $m $ch 8; for c in frozen v2b; do go $c-$ch-$m-r1 ${c%b} b-$c $m $ch 1; done; done; done
same() { local a=runs/bits-frozen-$1 b=runs/bits-v2b-$1; echo "bits $1: $(diff -rq $a/out $b/out > /dev/null && echo files same || echo files DIFFERENT), $(diff <(grep ' its ' $a/log | sed 's/ chem .*//') <(grep ' its ' $b/log | sed 's/ chem .*//') > /dev/null && echo step lines same || echo step lines DIFFERENT) ($(grep -c ' its ' $b/log))"; }
for x in "one 1" "one 4" "one 6" "one 8" "gri 1" "gri 8"; do y=(${=x}); n=$y[1]-$y[2]; s=0.5; [ $y[1] = gri ] && s=0.1
  go bits-frozen-$n frozen d17/b-frozen 100x40 $y[1] $y[2] snapshots=$s; go bits-v2b-$n v2 d17/b-v2b 100x40 $y[1] $y[2] snapshots=$s pressure_abs=0; same $n; done
for ch in one gri; do for c in frozen v2b; do for t in 0.002 0.5; do n=count-$c-$ch-$t; mkdir -p $P/runs/$n; export MPICOUNT_DIR=$P/runs/$n
  go $n ${c%b} bc-$c 100x40 $ch 8 px=4 py=2 balance=0 scalar_cache=0 elements=0 snapshots=$t; done; done; done
echo STEP3 DONE
