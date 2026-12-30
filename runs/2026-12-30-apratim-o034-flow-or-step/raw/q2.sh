#!/bin/zsh
# all steps split together (1, 2, 4, 8), for two step lists: the old rule's, and one with a first step of 1/8 of the explicit limit
cd REPO/results/o034
while ! grep -q 'Q1 DONE' q1.txt; do sleep 3; done
for n in 200 400; do
  O34_FIRST=0.125 ./run2.sh $n 0.1 f8
  for b in base f8; do for k in 1 2 4 8; do
    [ $b = base ] && awk '{t+=$1; if (t<=0.1002) print}' runs/$n/base.steps > runs/$n/base-list || cp runs/$n/f8.steps runs/$n/f8-list
    O34_STEPS=$PWD/runs/$n/$b-list O34_SPLIT=$k ./run2.sh $n $(awk '{t+=$1} END {printf "%.17g",t}' runs/$n/$b-list) $b-split$k
  done; done
done; echo Q2 DONE
