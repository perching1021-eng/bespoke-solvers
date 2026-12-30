#!/bin/zsh
cd REPO/results/o034
for n in 200 400; do
  ./run.sh $n 0.2 base
  export O34_STEPS=$PWD/runs/$n/base.steps
  O34_EPS=1e-6 O34_SEED=1 ./run.sh $n 0.2 noise1
  O34_EPS=1e-6 O34_SEED=2 ./run.sh $n 0.2 noise2
  O34_EPS=1e-4 O34_SEED=1 ./run.sh $n 0.2 noise1e-4
  O34_EPS=1e-6 O34_CELL="$((n*3/10)) $((n*2/50))" ./run.sh $n 0.2 cell
  ./run.sh $n 0.2 tight pressure_tol=1e-9
  O34_EPS=1e-6 O34_SEED=1 ./run.sh $n 0.2 tight-noise1 pressure_tol=1e-9
  unset O34_STEPS
done; echo Q1 DONE
