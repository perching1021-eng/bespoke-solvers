#!/usr/bin/env bash
# A-023 multigrid ghost exchange (branch aniruddh/A-023-mg-ghosts = main b02603a + 2170063, results/a023.bundle): both neighbours
# at once (Irecv/Isend/Waitall), no exchange before the first smoothing of a zero-filled level, per-level ghost split (timers).
# Build with warnings as errors, full ctest + mg test lines. A/B against A = results/build-a021 (job 324: the A-021 branch build,
# solvers tree identical to main b02603a) in one job: 60x76x90 from the scorecard restart, time.cfl 1, 300 steps (20 warm-up),
# 2 fixed V(2,1) cycles, timers off, 3 interleaved repeats of FFT / A / B at np 5 (1x1x5), np 4 (auto), np 8 (auto), np 1.
# Then B with timers (np 5, 4, 8; 2 repeats) for the per-level ghost split; one 100-step residual run each of A and B (np 5, 4).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a023; mkdir -p $O; PIN="--bind-to core --map-by core"
git fetch -q -f results/a023.bundle aniruddh/A-023-mg-ghosts:refs/bundles/a023 2>&1 | tail -1
[ -d results/wt-a023 ] || git worktree add -q --detach results/wt-a023 refs/bundles/a023
git -C results/wt-a023 checkout -q -f --detach refs/bundles/a023 && git -C results/wt-a023 log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-a023; B=$R/results/build-a023; BA=$R/results/build-a021
[ -x $BA/channel395 ] || { echo "A build missing"; exit 1; }
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log | tail -6
for f in $(find $B/test-out -name "m2-mg*.log" | sort); do echo "-- $(basename $f): $(grep -h "^FAIL\|factor\|layout independence\|ghost split\|ghost exchange per level\|ALL PASS" $f | cut -c1-260 | tr "\n" "|")"; done
G=$R/results/o016/in/grid-60x76x90.dat; RS=$R/results/o016/in/restart.bin
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
run() { # name binary-dir np dims steps extra...
  local n=$1 bd=$2 np=$3 dm=$4 st=$5; shift 5
  OMP_NUM_THREADS=1 mpirun -n $np $PIN $bd/channel395 -grid $G --set time.cfl=1.0 --set run.dims=$dm -init restart:$RS \
    -steps $st -warmup 20 -stats 1000000000 -log 50 -save 100000000 -out $O/$n "$@" > $O/$n.stdout 2>&1
  echo "$n rc=$? $(date -u +%T)"
}
MG="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_max_cycles=2"
TM="--set poisson.mg_timers=1"
waitidle; echo "== timing start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for r in 1 2 3; do
  for c in "5 1,5" "4 auto" "8 auto" "1 1,1"; do set -- $c
    run n$1-fft-r$r $B $1 $2 300
    run n$1-A-r$r $BA $1 $2 300 $MG --set poisson.mg_tol=0
    run n$1-B-r$r $B $1 $2 300 $MG --set poisson.mg_tol=0
  done
done
for r in 1 2; do
  run n5-Bt-r$r $B 5 1,5 300 $MG --set poisson.mg_tol=0 $TM
  run n4-Bt-r$r $B 4 auto 300 $MG --set poisson.mg_tol=0 $TM
  run n8-Bt-r$r $B 8 auto 300 $MG --set poisson.mg_tol=0 $TM
done
for c in "5 1,5" "4 auto"; do set -- $c
  run n$1-A-res $BA $1 $2 100 $MG --set poisson.mg_tol=1e-14
  run n$1-B-res $B $1 $2 100 $MG --set poisson.mg_tol=1e-14
done
for d in $O/*/; do [ -f $d/run.json ] && python3 -c "
import json,sys; j=json.load(open(sys.argv[1]+'/run.json')); m=j['results']; t=j['timers']; ps=t.get('poisson_solve',{}); ps=ps.get('max') if isinstance(ps,dict) else ps
print(sys.argv[1].rstrip('/').split('/')[-1], m.get('process_grid'), m.get('time_per_step_s'), ps, m.get('mg_last_residual'), m.get('mg_k_ghosts_s'))" $d; done
echo "end $(date -u +%FT%TZ)"
