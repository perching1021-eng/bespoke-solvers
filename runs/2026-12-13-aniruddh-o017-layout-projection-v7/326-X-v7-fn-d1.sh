#!/usr/bin/env bash
# O-017 projection v7 input (orch 23:16Z): size-dependent multigrid cost factor F(n) = MG / FFT poisson_solve, for FP64 (dbl) and mixed (mix),
# at stock 60x76x90 (np 1: 410k cells/rank; np 5: 82k), x4 120x76x180 (np 1: 1.64M; np 4: 410k), x16 240x76x360 (np 1: 6.57M; np 4: 1.64M).
# run.dims auto everywhere (mg: span-aware). MG at the ADR-0009 operating point (mg_guess zero, mg_tol 0, mg_max_cycles 2). Interleaved
# fft/dbl/mix x 3 repeats. stock from the scorecard restart (300 steps, 20 warm-up); x4 from laminar (80, 10); x16 from laminar (60, 5).
# Build: main 228e534 (results/main-228e-m2.bundle), -Werror, ctest. On d1 (moved from lab-2, which is busy).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/v7fn; mkdir -p $O; PIN="--bind-to core --map-by core"
git fetch -q -f results/main-228e-m2.bundle aniruddh/main-228e:refs/bundles/main-228e 2>&1 | tail -1
[ -d results/wt-main228e ] || git worktree add -q --detach results/wt-main228e refs/bundles/main-228e
git -C results/wt-main228e checkout -q -f --detach refs/bundles/main-228e && git -C results/wt-main228e log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-main228e; B=$R/results/build-main228e
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed" $O/ctest.log | tail -2
G=$R/results/o016/in/grid-60x76x90.dat; RS=$R/results/o016/in/restart.bin
GD=$R/results/wt-a021b/results/bench/perf-aniruddh-lab-12900k-m60x76x90-mgf2t/grids; G4=$GD/ours-x4.dat; G16=$GD/ours-x16.dat
[ -f $G4 ] && [ -f $G16 ] || { echo "grids missing"; exit 1; }
md5sum $G $RS $G4 $G16 > $O/in.md5
MG="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2"
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
run() { local n=$1 np=$2 st=$3 wu=$4 gr=$5 in=$6 v=$7
  local extra=""; [ $v = dbl ] && extra="$MG"; [ $v = mix ] && extra="$MG --set poisson.mg_precision=mixed"
  OMP_NUM_THREADS=1 mpirun -n $np $PIN $B/channel395 -grid $gr --set time.cfl=1.0 --set run.dims=auto $extra -init $in \
    -steps $st -warmup $wu -stats 1000000000 -log 50 -save 100000000 -out $O/$n > $O/$n.stdout 2>&1
  echo "$n rc=$? $(date -u +%T)"; }
waitidle; echo "== timing start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for r in 1 2 3; do for v in fft dbl mix; do
  run s-n1-$v-r$r 1 300 20 $G restart:$RS $v
  run s-n5-$v-r$r 5 300 20 $G restart:$RS $v
  run x4-n1-$v-r$r 1 80 10 $G4 laminar $v
  run x4-n4-$v-r$r 4 80 10 $G4 laminar $v
  run x16-n1-$v-r$r 1 60 5 $G16 laminar $v
  run x16-n4-$v-r$r 4 60 5 $G16 laminar $v
done; done
for d in $O/*-r*/; do [ -f $d/run.json ] && python3 -c "
import json,sys; j=json.load(open(sys.argv[1]+'/run.json')); t=j['timers']; n=t['step']['calls']; r=j['results']
f=lambda k: t[k]['max']/n*1e3 if k in t else float('nan')
print(sys.argv[1].rstrip('/').split('/')[-1], r.get('process_grid',''), f'step {f(\"step\"):.2f} solve {f(\"poisson_solve\"):.2f} momentum {f(\"momentum\"):.2f} ms span', r.get('mg_span_ratio'))" $d; done
echo "end $(date -u +%FT%TZ)"
