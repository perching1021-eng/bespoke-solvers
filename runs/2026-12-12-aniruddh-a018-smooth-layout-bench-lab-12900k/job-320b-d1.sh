#!/usr/bin/env bash
# A-018 step 1: micro-benchmark of one red-black y-line colour pass (PoissonMG::smooth's arithmetic), layout A (x rows, current) vs
# B (y slowest, long stride-2 loops), FP64 and FP32, at the level sizes of 60x76x90 on 5 ranks (1x1x5) and on 1 rank. One P-core, idle.
R=$HOME/bespoke-solvers; cd $R || exit 1
set -u
O=$R/results/a018; mkdir -p $O
g++ --version | head -1 | tee $O/compiler.txt
g++ -std=c++17 -O3 -march=native -DNDEBUG -o $O/smooth_bench $O/smooth_bench.cpp 2> $O/build.log || { cat $O/build.log; exit 1; }
for i in $(seq 60); do awk '{exit !($1 < 1.0)}' /proc/loadavg && break; sleep 20; done
echo "== start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for sz in "60 76 18 1500" "60 76 9 3000" "30 76 3 15000" "15 76 1 60000" "60 76 90 300" "60 76 45 600" "30 76 15 3000" "15 76 5 12000"; do
  taskset -c 2 $O/smooth_bench $sz
done | tee $O/bench.txt
echo "end $(date -u +%FT%TZ)"
