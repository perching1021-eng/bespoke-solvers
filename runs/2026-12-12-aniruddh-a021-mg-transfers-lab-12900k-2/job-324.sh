#!/usr/bin/env bash
# A-021 vectorisable multigrid transfers (branch aniruddh/A-021-mg-transfers = A-020 + 2cbd544, results/a021.bundle): build with warnings as
# errors, full ctest + mg test lines; -fopt-info-vec-optimized / -missed of poisson_mg.cpp (two separate compiles, the build's own flags);
# A/B against the A-020 build (results/build-a020, job 323) in the same job: 60x76x90 from the scorecard restart, time.cfl 1, 300 steps
# (20 warm-up), 2 fixed V(2,1) cycles, 3 interleaved repeats: np 5 (1x1x5) FFT / A / B, np 1 FFT / A / B (timers off); then B with timers
# (np 1, 5, 4 auto) for the new split; one 100-step residual run each for A and B at np 5 (mg_tol 1e-14, cap 2).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a021; mkdir -p $O; PIN="--bind-to core --map-by core"
git fetch -q -f results/a021.bundle aniruddh/A-021-mg-transfers:refs/bundles/a021 2>&1 | tail -1
[ -d results/wt-a021 ] || git worktree add -q --detach results/wt-a021 refs/bundles/a021
git -C results/wt-a021 checkout -q -f --detach refs/bundles/a021 && git -C results/wt-a021 log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-a021; B=$R/results/build-a021; BA=$R/results/build-a020
[ -x $BA/channel395 ] || { echo "A build missing"; exit 1; }
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON -DCMAKE_EXPORT_COMPILE_COMMANDS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log | tail -6
for f in $(find $B/test-out -name "m2-mg*.log" | sort); do echo "-- $(basename $f): $(grep -h "^FAIL\|factor\|layout independence\|mixed precision\|kernel shares\|ALL PASS" $f | cut -c1-200 | tr "\n" "|")"; done
for kind in optimized missed; do python3 - $B/compile_commands.json $O $kind <<'PY'
import json, shlex, subprocess, sys
cc = [c for c in json.load(open(sys.argv[1])) if c["file"].endswith("core/poisson_mg.cpp")][0]
args = shlex.split(cc["command"]) if "command" in cc else cc["arguments"]
i = args.index("-o"); args[i + 1] = "/dev/null"
o, kind = sys.argv[2], sys.argv[3]
args += [f"-fopt-info-vec-{kind}={o}/vec-{kind}.txt"]
r = subprocess.run(args, cwd=cc["directory"], capture_output=True, text=True)
print("vec report", kind, "rc", r.returncode, r.stderr[-300:])
PY
done
wc -l $O/vec-optimized.txt $O/vec-missed.txt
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
  run n5-fft-r$r $B 5 1,5 300
  run n5-A-r$r $BA 5 1,5 300 $MG --set poisson.mg_tol=0
  run n5-B-r$r $B 5 1,5 300 $MG --set poisson.mg_tol=0
  run n1-fft-r$r $B 1 1,1 300
  run n1-A-r$r $BA 1 1,1 300 $MG --set poisson.mg_tol=0
  run n1-B-r$r $B 1 1,1 300 $MG --set poisson.mg_tol=0
done
for r in 1 2 3; do
  run n5-Bt-r$r $B 5 1,5 300 $MG --set poisson.mg_tol=0 $TM
  run n1-Bt-r$r $B 1 1,1 300 $MG --set poisson.mg_tol=0 $TM
  run n4-Bt-r$r $B 4 auto 300 $MG --set poisson.mg_tol=0 $TM
done
run n5-A-res $BA 5 1,5 100 $MG --set poisson.mg_tol=1e-14
run n5-B-res $B 5 1,5 100 $MG --set poisson.mg_tol=1e-14
for d in $O/*/; do [ -f $d/run.json ] && python3 -c "
import json,sys; j=json.load(open(sys.argv[1]+'/run.json')); m=j['results']; t=j['timers']; ps=t.get('poisson_solve',{}); ps=ps.get('max') if isinstance(ps,dict) else ps
ks=' '.join(f\"{k[5:-2]}={m[k]:.3f}\" for k in sorted(m) if k.startswith('mg_k_') and not k.endswith('_max_s'))
print(sys.argv[1].rstrip('/').split('/')[-1], m.get('process_grid'), m.get('time_per_step_s'), ps, m.get('mg_last_residual'), ks)" $d; done
echo "end $(date -u +%FT%TZ)"
