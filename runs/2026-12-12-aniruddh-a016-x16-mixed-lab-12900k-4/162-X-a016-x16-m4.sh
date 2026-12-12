#!/usr/bin/env bash
# A-016 follow-up on aniruddh-lab-12900k-4: is the multigrid solve DRAM-bound on the large mesh, and does FP32 cycling (poisson.mg_precision=
# mixed, merged in #77) pay there? x16 (240x76x360) from laminar, 60 steps (5 warm-up) as the perf series, np 4 (run.dims auto: 2x1x2) and
# np 1, interleaved x 3: FFT / mg double / mg mixed, 2 fixed V(2,1) cycles; then one run each of double and mixed with timers at np 4.
# Build: results/build-perf-a021b (5ed565b = main b02603a's solver tree). Waits until idle.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a016x16; mkdir -p $O; BD=$R/results/build-perf-a021b
G=$R/results/wt-a021b/results/bench/perf-aniruddh-lab-12900k-4-m60x76x90-mgf2t/grids/ours-x16.dat
[ -x $BD/channel395 ] && [ -f $G ] || { echo "missing build or grid"; exit 1; }
git -C results/wt-a021b log --oneline -1 | tee $O/commit.txt
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
run() { # name np extra...
  local n=$1 np=$2; shift 2
  OMP_NUM_THREADS=1 mpirun -n $np --bind-to core --map-by core $BD/channel395 -grid $G --set time.cfl=1.0 -init laminar \
    -steps 60 -warmup 5 -stats 1000000000 -log 20 -save 100000000 -out $O/$n "$@" > $O/$n.stdout 2>&1
  echo "$n rc=$? $(date -u +%T)"
}
MG="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2"
waitidle; echo "== start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for r in 1 2 3; do
  run n4-fft-r$r 4
  run n4-dbl-r$r 4 $MG
  run n4-mix-r$r 4 $MG --set poisson.mg_precision=mixed
  run n1-dbl-r$r 1 $MG
  run n1-mix-r$r 1 $MG --set poisson.mg_precision=mixed
done
run n4-dbl-t 4 $MG --set poisson.mg_timers=1
run n4-mix-t 4 $MG --set poisson.mg_precision=mixed --set poisson.mg_timers=1
for d in $O/n*/; do [ -f $d/run.json ] && python3 -c "
import json,sys; j=json.load(open(sys.argv[1]+'/run.json')); t=j['timers']; m=j['results']; n=t['step']['calls']
f=lambda k: t[k]['max']/n*1e3 if k in t else float('nan')
print(sys.argv[1].rstrip('/').split('/')[-1], m.get('process_grid'), f'step {f(\"step\"):.1f} solve {f(\"poisson_solve\"):.1f} momentum {f(\"momentum\"):.1f} ms', m.get('mg_last_residual'))" $d; done
echo "end $(date -u +%FT%TZ)"
