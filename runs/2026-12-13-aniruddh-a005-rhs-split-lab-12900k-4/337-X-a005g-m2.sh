#!/usr/bin/env bash
# A-005: G = 088d813 (chan_solver compiles with -fopenmp-simd instead of linking OpenMP; same source as B; results/a005g.bundle).
# Build G (-Werror, ctest), vectorisation verdicts for rhs, identity vs A (restart.bin cmp, np 1 and np 4), timing A/B/G interleaved x 3
# (A = results/build-a023b = main's channel.cpp, B = results/build-a005 = 85c83c8). Same cases as job 331.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a005ab4; mkdir -p $O; PIN="--bind-to core --map-by core"
git fetch -q -f results/a005g.bundle aniruddh/A-005-rhs-simd:refs/bundles/a005g 2>&1 | tail -1
[ -d results/wt-a005g ] || git worktree add -q --detach results/wt-a005g refs/bundles/a005g
git -C results/wt-a005g checkout -q -f --detach refs/bundles/a005g && git -C results/wt-a005g log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-a005g; BA=$R/results/build-a023b; BB=$R/results/build-a005; BG=$R/results/build-a005g
cmake -S $W/solvers/channel395 -B $BG -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON -DCMAKE_EXPORT_COMPILE_COMMANDS=ON > $O/build.log 2>&1 && cmake --build $BG -j 16 >> $O/build.log 2>&1 || { echo "build G failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest G $(date -u +%FT%TZ)"; ctest --test-dir $BG --output-on-failure > $O/ctest.log 2>&1; echo "ctest G rc=$?"; grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log | tail -4
python3 - $BG/compile_commands.json $O <<'PY'
import json, shlex, subprocess, sys
cc = [c for c in json.load(open(sys.argv[1])) if c["file"].endswith("case/channel.cpp")][0]
args = shlex.split(cc["command"]) if "command" in cc else cc["arguments"]
i = args.index("-o"); args[i + 1] = "/dev/null"
r = subprocess.run(args + [f"-fopt-info-vec-all={sys.argv[2]}/vecall-G.txt"], cwd=cc["directory"], capture_output=True, text=True)
print("vec-all G rc", r.returncode, r.stderr[-300:])
PY
grep -o -- "-fopenmp-simd\|-fopenmp\b" $BG/compile_commands.json | sort | uniq -c
echo "-- G: rhs verdicts"; grep -E "channel.cpp:(109|1[2-9][0-9]):[0-9]+: (optimized: loop vectorized|missed: (couldn|not vectorized: latch)|note: vectorized [0-9]+ loops)" $O/vecall-G.txt | sed 's#^.*channel.cpp:#channel.cpp:#' | cut -c1-160
G=$R/results/o016/in/grid-60x76x90.dat; RS=$R/results/o016/in/restart.bin
G4=$(ls $R/results/wt-main3/results/bench/perf-aniruddh-lab-12900k-2-m60x76x90/grids/ours-x4.dat)
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
run() { local n=$1 bd=$2 np=$3 st=$4 wu=$5 gr=$6 in=$7; shift 7
  OMP_NUM_THREADS=1 mpirun -n $np $PIN $bd/channel395 -grid $gr --set time.cfl=1.0 -init $in \
    -steps $st -warmup $wu -stats 1000000000 -log 50 -save 100000000 -out $O/$n "$@" > $O/$n.stdout 2>&1
  echo "$n rc=$? $(date -u +%T)"; }
waitidle; echo "== identity $(date -u +%FT%TZ)"
for np in 1 4; do for v in A G; do bd=$BA; [ $v = G ] && bd=$BG
  OMP_NUM_THREADS=1 mpirun -n $np $PIN $bd/channel395 -grid $G --set time.cfl=1.0 -init restart:$RS -steps 100 -stats 1000000000 -log 50 \
    -save 100 -out $O/id-n$np-$v > $O/id-n$np-$v.stdout 2>&1; echo "id-n$np-$v rc=$?"; done
  cmp -s $O/id-n$np-A/restart.bin $O/id-n$np-G/restart.bin && echo "identity np$np A vs G: restart.bin IDENTICAL" || echo "identity np$np A vs G: restart.bin DIFFERS ($(cmp $O/id-n$np-A/restart.bin $O/id-n$np-G/restart.bin | head -1))"
done
waitidle; echo "== timing start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for r in 1 2 3; do for v in A B G; do bd=$BA; [ $v = B ] && bd=$BB; [ $v = G ] && bd=$BG
  run s1-$v-r$r $bd 1 300 20 $G restart:$RS --set run.dims=1,1
  run s5-$v-r$r $bd 5 300 20 $G restart:$RS --set run.dims=1,5
  run x4-$v-r$r $bd 1 80 10 $G4 laminar --set run.dims=1,1
done; done
for d in $O/s*/ $O/x4*/; do [ -f $d/run.json ] && python3 -c "
import json,sys; j=json.load(open(sys.argv[1]+'/run.json')); t=j['timers']; n=t['step']['calls']
f=lambda k: t[k]['max']/n*1e3 if k in t else float('nan')
print(sys.argv[1].rstrip('/').split('/')[-1], f'step {f(\"step\"):.2f} momentum {f(\"momentum\"):.2f} sgs {f(\"sgs\"):.2f} poisson {f(\"poisson\"):.2f} ms')" $d; done
echo "end $(date -u +%FT%TZ)"
