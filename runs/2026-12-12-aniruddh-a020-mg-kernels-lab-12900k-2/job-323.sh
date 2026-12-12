#!/usr/bin/env bash
# A-020 multigrid per-kernel timer split (branch aniruddh/A-020-mg-kernel-timers = A-016 + #78 + timers, results/a020.bundle): build with
# warnings as errors (compile_commands exported), full ctest + the mg test lines (3d: timers); the -fopt-info-vec report of
# poisson_mg.cpp under the build's own flags (orch 20:43Z); then real runs from the scorecard restart, time.cfl 1, 300 steps (20 warm-up),
# 2 fixed V(2,1) cycles (mg_tol 0), 3 interleaved repeats: np 5 (1x1x5, the A-012/A-016/A-017 setting): FFT, mg, mg+timers, mixed+timers;
# np 1: FFT, mg+timers; np 4 run.dims auto (span-aware: 4x1x1): FFT, mg+timers. Then x4 (120x76x180) np 4 auto from laminar, mg+timers,
# 100 steps (20 warm-up), 2 repeats (no FFT reference: shares only).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a020; mkdir -p $O; PIN="--bind-to core --map-by core"
git fetch -q -f results/a020.bundle aniruddh/A-020-mg-kernel-timers:refs/bundles/a020 2>&1 | tail -1
[ -d results/wt-a020 ] || git worktree add -q --detach results/wt-a020 refs/bundles/a020
git -C results/wt-a020 checkout -q -f --detach refs/bundles/a020 && git -C results/wt-a020 log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-a020; B=$R/results/build-a020
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON -DCMAKE_EXPORT_COMPILE_COMMANDS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log | tail -6
for f in $(find $B/test-out -name "m2-mg*.log" | sort); do echo "-- $(basename $f): $(grep -h "^FAIL\|kernel\|ALL PASS" $f | cut -c1-260 | tr "\n" "|")"; done
# vectorisation report: the build's own compile command for poisson_mg.cpp, plus -fopt-info
python3 - $B/compile_commands.json $O <<'PY'
import json, shlex, subprocess, sys
cc = [c for c in json.load(open(sys.argv[1])) if c["file"].endswith("core/poisson_mg.cpp")][0]
args = shlex.split(cc["command"]) if "command" in cc else cc["arguments"]
i = args.index("-o"); args[i + 1] = "/dev/null"
o = sys.argv[2]
args += [f"-fopt-info-vec-optimized={o}/vec-optimized.txt", f"-fopt-info-vec-missed={o}/vec-missed.txt"]
open(f"{o}/vec-cmd.txt", "w").write(" ".join(args) + "\n")
r = subprocess.run(args, cwd=cc["directory"], capture_output=True, text=True)
print("vec report rc", r.returncode, r.stderr[-500:])
PY
wc -l $O/vec-optimized.txt $O/vec-missed.txt
G=$R/results/o016/in/grid-60x76x90.dat; RS=$R/results/o016/in/restart.bin
G4=$R/results/wt-a015/results/bench/perf-aniruddh-lab-12900k-2-m60x76x90-mgf2/grids/ours-x4.dat
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
run() { # name np dims steps extra...
  local n=$1 np=$2 dm=$3 st=$4; shift 4
  OMP_NUM_THREADS=1 mpirun -n $np $PIN $B/channel395 -grid $G --set time.cfl=1.0 --set run.dims=$dm -init restart:$RS \
    -steps $st -warmup 20 -stats 1000000000 -log 50 -save 100000000 -out $O/$n "$@" > $O/$n.stdout 2>&1
  echo "$n rc=$? $(date -u +%T)"
}
MG="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_max_cycles=2 --set poisson.mg_tol=0"
TM="--set poisson.mg_timers=1"
waitidle; echo "== timing start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for r in 1 2 3; do
  run n5-fft-r$r 5 1,5 300
  run n5-mg-r$r 5 1,5 300 $MG
  run n5-mgt-r$r 5 1,5 300 $MG $TM
  run n5-mxt-r$r 5 1,5 300 $MG $TM --set poisson.mg_precision=mixed
  run n1-fft-r$r 1 1,1 300
  run n1-mgt-r$r 1 1,1 300 $MG $TM
  run n4-fft-r$r 4 auto 300
  run n4-mgt-r$r 4 auto 300 $MG $TM
done
for r in 1 2; do
  OMP_NUM_THREADS=1 mpirun -n 4 $PIN $B/channel395 -grid $G4 --set time.cfl=1.0 --set run.dims=auto -steps 100 -warmup 20 -stats 1000000000 \
    -log 50 -save 100000000 -out $O/x4n4-mgt-r$r $MG $TM > $O/x4n4-mgt-r$r.stdout 2>&1; echo "x4n4-mgt-r$r rc=$? $(date -u +%T)"
done
grep -h "process grid\|Poisson: multigrid" $O/n4-mgt-r1/log.txt $O/x4n4-mgt-r1/log.txt | cut -c1-250
for d in $O/*/; do [ -f $d/run.json ] && python3 -c "
import json,sys; j=json.load(open(sys.argv[1]+'/run.json')); m=j['results']; t=j['timers']; ps=t.get('poisson_solve',{}); ps=ps.get('max') if isinstance(ps,dict) else ps
ks=' '.join(f\"{k[5:-2]}={m[k]:.3f}\" for k in sorted(m) if k.startswith('mg_k_') and not k.endswith('_max_s'))
print(sys.argv[1].rstrip('/').split('/')[-1], m.get('process_grid'), m.get('time_per_step_s'), ps, m.get('mg_solve_s'), ks)" $d; done
echo "end $(date -u +%FT%TZ)"
