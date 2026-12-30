#!/bin/zsh
cd REPO/results/o034
while ! grep -q 'Q2 DONE' q2.txt; do sleep 3; done
T() { awk '{t+=$1} END {printf "%.17g",t}' $1; }
# noise at small steps: does it choose the branch?
for b in base f8; do for e in 1e-6 1e-4; do for s in 1 2; do
  O34_STEPS=$PWD/runs/200/$b-list O34_SPLIT=8 O34_EPS=$e O34_SEED=$s ./run2.sh 200 0.03 $b-split8-e$e-s$s; done; done; done
# parts: gas coming in through an outlet has the state of its cell (own); no chemistry (nochem)
for n in 200 400; do for v in own nochem; do
  [ $v = own ] && export O34_OWN=1 || export O34_NOCHEM=1
  for f in base f8; do
    [ $f = f8 ] && export O34_FIRST=0.125
    ./run2.sh $n 0.1 $v-$f; unset O34_FIRST
    cp runs/$n/$v-$f.steps runs/$n/$v-$f-list
    for k in 1 2 4 8; do [ $n = 400 -a $k = 8 ] && continue; [ $n = 400 -a $f = f8 ] && continue
      O34_STEPS=$PWD/runs/$n/$v-$f-list O34_SPLIT=$k ./run2.sh $n 0.1 $v-$f-split$k; done
  done; unset O34_OWN O34_NOCHEM
done; done
echo Q3 DONE
# how a difference between two starts fades, to 0.2 s, and meshes with "own"
for f in base f8; do [ $f = f8 ] && export O34_FIRST=0.125
  ./run2.sh 400 "0.02 0.05 0.1 0.2" fade-$f out=$PWD/runs/400/fade-$f
  for n in 100 200 400 800; do O34_OWN=1 ./run2.sh $n "0.002 0.005 0.01 0.02 0.05 0.1" ownmesh-$f out=$PWD/runs/$n/ownmesh-$f; done
  unset O34_FIRST; done
echo Q4 DONE
