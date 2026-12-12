#!/usr/bin/env bash
# A-005 probe: is the third rhs loop (left scalar by GCC's PRE / jump threading, job 335) worth having? Same source as B (85c83c8, results/wt-a005).
# E = B + -fno-tree-pre, F = B + -fno-thread-jumps (whole build, probe only). Vectorised-loop count for rhs, identity vs A (np 1 and np 4),
# timing A/B/E/F interleaved x 3 at s1, s5, x4 as job 331.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a005ab3; mkdir -p $O; PIN="--bind-to core --map-by core"
W=$R/results/wt-a005; git -C $W log --oneline -1 | tee $O/commit.txt
BA=$R/results/build-a023b; BB=$R/results/build-a005; BE=$R/results/build-a005e; BF=$R/results/build-a005f
for v in E F; do bd=$BE; fl=-fno-tree-pre; [ $v = F ] && { bd=$BF; fl=-fno-thread-jumps; }
  cmake -S $W/solvers/channel395 -B $bd -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DCMAKE_CXX_FLAGS=$fl > $O/build-$v.log 2>&1 && cmake --build $bd -j 16 >> $O/build-$v.log 2>&1 || { echo "build $v failed"; tail -30 $O/build-$v.log; exit 1; }
  echo "== ctest $v"; ctest --test-dir $bd --output-on-failure > $O/ctest-$v.log 2>&1; echo "ctest $v rc=$?"; grep -E "tests passed|tests failed" $O/ctest-$v.log | tail -2
  python3 - $bd/compile_commands.json $O $v <<'PY'
import json, shlex, subprocess, sys, re
cc = [c for c in json.load(open(sys.argv[1])) if c["file"].endswith("case/channel.cpp")][0]
args = shlex.split(cc["command"]) if "command" in cc else cc["arguments"]
i = args.index("-o"); args[i + 1] = "/dev/null"
rep = f"{sys.argv[2]}/vecall-{sys.argv[3]}.txt"
subprocess.run(args + [f"-fopt-info-vec-all={rep}"], cwd=cc["directory"], capture_output=True, text=True)
t = open(rep).read()
print(sys.argv[3], "rhs:", re.findall(r"channel\.cpp:109:\d+: note: vectorized (\d+) loops in function", t), "loops vectorized;",
      "updateNut:", re.findall(r"channel\.cpp:246:\d+: note: vectorized (\d+) loops in function", t))
PY
done
G=$R/results/o016/in/grid-60x76x90.dat; RS=$R/results/o016/in/restart.bin
G4=$(ls $R/results/wt-main3/results/bench/perf-aniruddh-lab-12900k-2-m60x76x90/grids/ours-x4.dat)
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
run() { local n=$1 bd=$2 np=$3 st=$4 wu=$5 gr=$6 in=$7; shift 7
  OMP_NUM_THREADS=1 mpirun -n $np $PIN $bd/channel395 -grid $gr --set time.cfl=1.0 -init $in \
    -steps $st -warmup $wu -stats 1000000000 -log 50 -save 100000000 -out $O/$n "$@" > $O/$n.stdout 2>&1
  echo "$n rc=$? $(date -u +%T)"; }
waitidle; echo "== identity $(date -u +%FT%TZ)"
for np in 1 4; do for v in A E F; do bd=$BA; [ $v = E ] && bd=$BE; [ $v = F ] && bd=$BF
  OMP_NUM_THREADS=1 mpirun -n $np $PIN $bd/channel395 -grid $G --set time.cfl=1.0 -init restart:$RS -steps 100 -stats 1000000000 -log 50 \
    -save 100 -out $O/id-n$np-$v > $O/id-n$np-$v.stdout 2>&1; echo "id-n$np-$v rc=$?"; done
  for v in E F; do cmp -s $O/id-n$np-A/restart.bin $O/id-n$np-$v/restart.bin && echo "identity np$np A vs $v: restart.bin IDENTICAL" || echo "identity np$np A vs $v: restart.bin DIFFERS ($(cmp $O/id-n$np-A/restart.bin $O/id-n$np-$v/restart.bin | head -1))"; done
done
waitidle; echo "== timing start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for r in 1 2 3; do for v in A B E F; do bd=$BA; [ $v = B ] && bd=$BB; [ $v = E ] && bd=$BE; [ $v = F ] && bd=$BF
  run s1-$v-r$r $bd 1 300 20 $G restart:$RS --set run.dims=1,1
  run s5-$v-r$r $bd 5 300 20 $G restart:$RS --set run.dims=1,5
  run x4-$v-r$r $bd 1 80 10 $G4 laminar --set run.dims=1,1
done; done
for d in $O/s*/ $O/x4*/; do [ -f $d/run.json ] && python3 -c "
import json,sys; j=json.load(open(sys.argv[1]+'/run.json')); t=j['timers']; n=t['step']['calls']
f=lambda k: t[k]['max']/n*1e3 if k in t else float('nan')
print(sys.argv[1].rstrip('/').split('/')[-1], f'step {f(\"step\"):.2f} momentum {f(\"momentum\"):.2f} sgs {f(\"sgs\"):.2f} poisson {f(\"poisson\"):.2f} ms')" $d; done
echo "end $(date -u +%FT%TZ)"
