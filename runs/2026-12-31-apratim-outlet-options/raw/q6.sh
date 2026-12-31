#!/bin/zsh
# returning gas at 2000 K, the start temperature, instead of 293 K; steps as chosen, then all split
cd REPO/results/o034
for n in 200 400; do ./run2.sh $n 0.02 hot outlet_temperature=2000; cp runs/$n/hot.steps runs/$n/hot-list
  for k in 1 2 4; do O34_STEPS=$PWD/runs/$n/hot-list O34_SPLIT=$k ./run2.sh $n 0.02 hot-split$k outlet_temperature=2000; done
  O34_FIRST=0.125 ./run2.sh $n 0.02 hot-f8 outlet_temperature=2000; done; echo Q6 DONE
