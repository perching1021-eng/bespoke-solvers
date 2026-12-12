#!/usr/bin/env bash
# A-005: Channel::rhs per row with u/v/w in separate omp simd loops (branch aniruddh/A-005-rhs-simd, 922b96d + the OpenMP link of chan_solver, results/a005.bundle).
# B = that commit (-Werror, ctest); C = B built with -fno-math-errno (lets WALE's sqrt loop vectorise; config only); A = results/build-a023b
# (main + A-023; channel.cpp identical to main). Vectorisation reports of channel.cpp for B and C. Identity: 100 steps from the scorecard
# restart, FFT, np 1 and np 4, restart.bin of A, B, C compared with cmp. Timing (momentum, sgs, step timers): A/B/C interleaved x 3,
# stock 60x76x90 from the restart at np 1 and np 5 (300 steps, 20 warm-up), x4 120x76x180 from laminar at np 1 (80 steps, 10 warm-up).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a005ab; mkdir -p $O; PIN="--bind-to core --map-by core"
git fetch -q -f results/a005.bundle aniruddh/A-005-rhs-simd:refs/bundles/a005 2>&1 | tail -1
[ -d results/wt-a005 ] || git worktree add -q --detach results/wt-a005 refs/bundles/a005
git -C results/wt-a005 checkout -q -f --detach refs/bundles/a005 && git -C results/wt-a005 log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-a005; BA=$R/results/build-a023b; BB=$R/results/build-a005; BC=$R/results/build-a005c
[ -x $BA/channel395 ] || { echo "A build missing"; exit 1; }
cmake -S $W/solvers/channel395 -B $BB -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON -DCMAKE_EXPORT_COMPILE_COMMANDS=ON > $O/build.log 2>&1 && cmake --build $BB -j 16 >> $O/build.log 2>&1 || { echo "build B failed"; tail -30 $O/build.log; exit 1; }
cmake -S $W/solvers/channel395 -B $BC -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DCMAKE_CXX_FLAGS=-fno-math-errno > $O/buildc.log 2>&1 && cmake --build $BC -j 16 >> $O/buildc.log 2>&1 || { echo "build C failed"; tail -30 $O/buildc.log; exit 1; }
echo "== ctest B $(date -u +%FT%TZ)"; ctest --test-dir $BB --output-on-failure > $O/ctest.log 2>&1; echo "ctest B rc=$?"; grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log | tail -4
echo "== ctest C $(date -u +%FT%TZ)"; ctest --test-dir $BC --output-on-failure > $O/ctestc.log 2>&1; echo "ctest C rc=$?"; grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctestc.log | tail -4
for v in B C; do bd=$BB; [ $v = C ] && bd=$BC; python3 - $bd/compile_commands.json $O $v <<'PY'
import json, shlex, subprocess, sys
cc = [c for c in json.load(open(sys.argv[1])) if c["file"].endswith("case/channel.cpp")][0]
args = shlex.split(cc["command"]) if "command" in cc else cc["arguments"]
i = args.index("-o"); args[i + 1] = "/dev/null"
o, v = sys.argv[2], sys.argv[3]
open(f"{o}/flags-{v}.txt", "w").write(" ".join(args) + "\n")
r = subprocess.run(args + [f"-fopt-info-vec-optimized={o}/vec-{v}.txt"], cwd=cc["directory"], capture_output=True, text=True)
print("vec report", v, "rc", r.returncode, r.stderr[-300:])
PY
echo "-- $v vectorised loops in channel.cpp (line: count)"; grep -o "channel.cpp:[0-9]*:[0-9]*: optimized: loop vectorized" $O/vec-$v.txt | cut -d: -f2 | sort -n | uniq -c | tr "\n" " "; echo
done
G=$R/results/o016/in/grid-60x76x90.dat; RS=$R/results/o016/in/restart.bin
G4=$(ls $R/results/wt-main3/results/bench/perf-aniruddh-lab-12900k-2-m60x76x90/grids/ours-x4.dat)
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
run() { # name binary-dir np steps warmup grid init extra...
  local n=$1 bd=$2 np=$3 st=$4 wu=$5 gr=$6 in=$7; shift 7
  OMP_NUM_THREADS=1 mpirun -n $np $PIN $bd/channel395 -grid $gr --set time.cfl=1.0 -init $in \
    -steps $st -warmup $wu -stats 1000000000 -log 50 -save 100000000 -out $O/$n "$@" > $O/$n.stdout 2>&1
  echo "$n rc=$? $(date -u +%T)"
}
waitidle; echo "== identity $(date -u +%FT%TZ)"
for np in 1 4; do for v in A B C; do bd=$BA; [ $v = B ] && bd=$BB; [ $v = C ] && bd=$BC
  OMP_NUM_THREADS=1 mpirun -n $np $PIN $bd/channel395 -grid $G --set time.cfl=1.0 -init restart:$RS -steps 100 -stats 1000000000 -log 50 \
    -save 100 -out $O/id-n$np-$v > $O/id-n$np-$v.stdout 2>&1; echo "id-n$np-$v rc=$?"; done
  for v in B C; do cmp -s $O/id-n$np-A/restart.bin $O/id-n$np-$v/restart.bin && echo "identity np$np A vs $v: restart.bin IDENTICAL" || echo "identity np$np A vs $v: restart.bin DIFFERS ($(cmp $O/id-n$np-A/restart.bin $O/id-n$np-$v/restart.bin | head -1))"; done
done
waitidle; echo "== timing start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for r in 1 2 3; do for v in A B C; do bd=$BA; [ $v = B ] && bd=$BB; [ $v = C ] && bd=$BC
  run s1-$v-r$r $bd 1 300 20 $G restart:$RS --set run.dims=1,1
  run s5-$v-r$r $bd 5 300 20 $G restart:$RS --set run.dims=1,5
  run x4-$v-r$r $bd 1 80 10 $G4 laminar --set run.dims=1,1
done; done
for d in $O/s*/ $O/x4*/; do [ -f $d/run.json ] && python3 -c "
import json,sys; j=json.load(open(sys.argv[1]+'/run.json')); t=j['timers']; n=t['step']['calls']
f=lambda k: t[k]['max']/n*1e3 if k in t else float('nan')
print(sys.argv[1].rstrip('/').split('/')[-1], f'step {f(\"step\"):.2f} momentum {f(\"momentum\"):.2f} sgs {f(\"sgs\"):.2f} poisson {f(\"poisson\"):.2f} ms')" $d; done
echo "end $(date -u +%FT%TZ)"
