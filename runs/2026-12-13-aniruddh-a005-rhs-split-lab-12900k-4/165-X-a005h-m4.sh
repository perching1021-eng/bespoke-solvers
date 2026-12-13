#!/usr/bin/env bash
# A-005: H = 8cdb1eb (Channel::rhs moved verbatim to channel_rhs.cpp, built with -fno-tree-pre under GCC so all three omp simd loops vectorise;
# chan_solver with -fopenmp-simd). results/a005h-m4.bundle. A = results/build-main228e (main 228e534, built by job 164; channel.cpp as main).
# Build H (-Werror, ctest), vectorised-loop counts (rhs in channel_rhs.cpp; updateNut in channel.cpp), identity vs A (restart.bin cmp, np 1 and
# np 4, FFT, 100 steps from the scorecard restart), timing A/H interleaved x 3: stock np 1 and np 5 (from the restart, 300 steps, 20 warm-up),
# x4 np 1 (laminar, 80 steps, 10 warm-up), momentum/sgs/poisson/step timers. Same cases as lab-2 jobs 331/336.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a005ab5; mkdir -p $O; PIN="--bind-to core --map-by core"
git fetch -q -f results/a005h-m4.bundle aniruddh/A-005-rhs-simd:refs/bundles/a005h 2>&1 | tail -1
[ -d results/wt-a005h ] || git worktree add -q --detach results/wt-a005h refs/bundles/a005h
git -C results/wt-a005h checkout -q -f --detach refs/bundles/a005h && git -C results/wt-a005h log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-a005h; BA=$R/results/build-main228e; BH=$R/results/build-a005h
[ -x $BA/channel395 ] || { echo "A build missing"; exit 1; }
cmake -S $W/solvers/channel395 -B $BH -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON -DCMAKE_EXPORT_COMPILE_COMMANDS=ON > $O/build.log 2>&1 && cmake --build $BH -j 16 >> $O/build.log 2>&1 || { echo "build H failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest H $(date -u +%FT%TZ)"; ctest --test-dir $BH --output-on-failure > $O/ctest.log 2>&1; echo "ctest H rc=$?"; grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log | tail -4
python3 - $BH/compile_commands.json $O <<'PY'
import json, shlex, subprocess, sys, re
for f, fn in (("case/channel_rhs.cpp", "Channel3rhs"), ("case/channel.cpp", "updateNut")):
    cc = [c for c in json.load(open(sys.argv[1])) if c["file"].endswith(f)][0]
    args = shlex.split(cc["command"]) if "command" in cc else cc["arguments"]
    i = args.index("-o"); args[i + 1] = "/dev/null"
    rep = f"{sys.argv[2]}/vecall-{f.split('/')[-1]}.txt"
    subprocess.run(args + [f"-fopt-info-vec-all={rep}"], cwd=cc["directory"], capture_output=True, text=True)
    t = open(rep).read()
    print(f, "flags:", " ".join(a for a in args if a.startswith("-fopenmp") or a.startswith("-fno-tree")),
          "| 'vectorized N loops in function' lines:", re.findall(re.escape(f.split('/')[-1]) + r":\d+:\d+: note: vectorized (\d+) loops in function", t))
PY
G=$R/results/o016/in/grid-60x76x90.dat; RS=$R/results/o016/in/restart.bin
G4=$R/results/wt-main3/results/bench/perf-aniruddh-lab-12900k-4-m60x76x90/grids/ours-x4.dat
md5sum $G $RS $G4 > $O/in.md5
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
run() { local n=$1 bd=$2 np=$3 st=$4 wu=$5 gr=$6 in=$7; shift 7
  OMP_NUM_THREADS=1 mpirun -n $np $PIN $bd/channel395 -grid $gr --set time.cfl=1.0 -init $in \
    -steps $st -warmup $wu -stats 1000000000 -log 50 -save 100000000 -out $O/$n "$@" > $O/$n.stdout 2>&1
  echo "$n rc=$? $(date -u +%T)"; }
waitidle; echo "== identity $(date -u +%FT%TZ)"
for np in 1 4; do for v in A H; do bd=$BA; [ $v = H ] && bd=$BH
  OMP_NUM_THREADS=1 mpirun -n $np $PIN $bd/channel395 -grid $G --set time.cfl=1.0 -init restart:$RS -steps 100 -stats 1000000000 -log 50 \
    -save 100 -out $O/id-n$np-$v > $O/id-n$np-$v.stdout 2>&1; echo "id-n$np-$v rc=$?"; done
  cmp -s $O/id-n$np-A/restart.bin $O/id-n$np-H/restart.bin && echo "identity np$np A vs H: restart.bin IDENTICAL" || echo "identity np$np A vs H: restart.bin DIFFERS ($(cmp $O/id-n$np-A/restart.bin $O/id-n$np-H/restart.bin | head -1))"
done
waitidle; echo "== timing start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for r in 1 2 3; do for v in A H; do bd=$BA; [ $v = H ] && bd=$BH
  run s1-$v-r$r $bd 1 300 20 $G restart:$RS --set run.dims=1,1
  run s5-$v-r$r $bd 5 300 20 $G restart:$RS --set run.dims=1,5
  run x4-$v-r$r $bd 1 80 10 $G4 laminar --set run.dims=1,1
done; done
for d in $O/s*/ $O/x4*/; do [ -f $d/run.json ] && python3 -c "
import json,sys; j=json.load(open(sys.argv[1]+'/run.json')); t=j['timers']; n=t['step']['calls']
f=lambda k: t[k]['max']/n*1e3 if k in t else float('nan')
print(sys.argv[1].rstrip('/').split('/')[-1], f'step {f(\"step\"):.2f} momentum {f(\"momentum\"):.2f} sgs {f(\"sgs\"):.2f} poisson {f(\"poisson\"):.2f} ms')" $d; done
echo "end $(date -u +%FT%TZ)"
