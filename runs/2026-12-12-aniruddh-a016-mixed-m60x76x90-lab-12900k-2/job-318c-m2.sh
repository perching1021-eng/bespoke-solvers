#!/usr/bin/env bash
# A-016 mixed-precision PoissonMG (branch aniruddh/A-016-mg-mixed, results/a016.bundle): build with warnings as errors, full ctest, the mg test
# lines (incl. 3c mixed); test_mg bench on 60x76x90 at np 1 and 5 (cold solves, FP64 and mixed); then F in real runs as a012-mg-round3 /
# A-017: 60x76x90 from the scorecard restart, time.cfl 1, np 5 (1 x 1 x 5, one rank per P-core), 300 steps (20 warm-up), 3 interleaved
# repeats of FFT, mg 2 fixed V(2,1) FP64 and mixed; one 100-step residual run each (mg_tol 1e-14, cap 2).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a016; mkdir -p $O; PIN="--bind-to core --map-by core"
git fetch -q -f results/a016.bundle aniruddh/A-016-mg-mixed:refs/bundles/a016 2>&1 | tail -1
[ -d results/wt-a016 ] || git worktree add -q --detach results/wt-a016 refs/bundles/a016
git -C results/wt-a016 checkout -q -f --detach refs/bundles/a016 && git -C results/wt-a016 log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-a016; B=$R/results/build-a016
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log | tail -6
for f in $(find $B/test-out -name "m2-mg*.log" -o -name "m3-dxz-*.log" -o -name "m4-dlxz-*.log" | sort); do echo "-- $(basename $f): $(grep -h "^FAIL\|factor\|layout independence\|mixed\|halo bytes\|same velocity\|ALL PASS" $f | cut -c1-200 | tr "\n" "|")"; done
G=$R/results/o016/in/grid-60x76x90.dat; RS=$R/results/o016/in/restart.bin
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
waitidle
for np in 1 5; do echo "== bench 60x76x90 np $np"; OMP_NUM_THREADS=1 mpirun -n $np $PIN $B/test_mg $G 1,1,$np bench 2>&1 | grep -E "^bench|^ranks|mixed|^info"; done
run() { # name steps extra...
  local n=$1 st=$2; shift 2
  OMP_NUM_THREADS=1 mpirun -n 5 $PIN $B/channel395 -grid $G --set time.cfl=1.0 --set run.dims=1,5 -init restart:$RS \
    -steps $st -warmup 20 -stats 1000000000 -log 50 -save 100000000 -out $O/$n "$@" > $O/$n.stdout 2>&1
  echo "$n rc=$? $(date -u +%T)"
}
MG="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_max_cycles=2"
waitidle; echo "== timing start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for r in 1 2 3; do
  run fft-r$r 300
  run f64x2-r$r 300 $MG --set poisson.mg_tol=0
  run mixx2-r$r 300 $MG --set poisson.mg_tol=0 --set poisson.mg_precision=mixed
done
run f64x2-res 100 $MG --set poisson.mg_tol=1e-14
run mixx2-res 100 $MG --set poisson.mg_tol=1e-14 --set poisson.mg_precision=mixed
grep -h "Poisson: multigrid" $O/mixx2-r1/log.txt | cut -c1-250
for d in $O/*/; do [ -f $d/run.json ] && python3 -c "import json,sys; j=json.load(open(sys.argv[1]+'/run.json')); m=j['results']; t=j['timers']; ps=t.get('poisson_solve',{}); ps=ps.get('max') if isinstance(ps,dict) else ps; print(sys.argv[1].rstrip('/').split('/')[-1], m.get('time_per_step_s'), ps, m.get('mg_cycles_per_solve'), m.get('mg_last_residual'), m.get('halo_bytes_per_step'))" $d; done
echo "end $(date -u +%FT%TZ)"
