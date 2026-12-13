#!/usr/bin/env bash
# A-056 (PR #170, cfc4b3e on main 0c58ca0) evaluation, lab-4, after the ITEM 2 series (queue order). Pre-registered in the PR body and
# sent to orch 2026-12-13 21:55 UTC, before any result:
# 1. Build -Werror (branch + main), full ctest on the branch (native build; CI runs it without -march=native).
# 2. Bitwise: restart.bin main vs branch after 40 steps on the scorecard meshes, np 4: v7 C1 40x50x48 (v7 keys) and v8 D1 60x50x48
#    (v8 keys: v7 + momentum.reciprocal), and x16 240x50x192 (v7 keys, run.dims auto). Expected IDENTICAL on all three (the
#    arithmetic is untouched; the file's bytes are written by the same code, then renamed).
# 3. Timing, x16 np 4 P-cores 0-3, v7 keys, 305 steps (one final save inside the timed loop, as in the cards' runs), ABBA x 3
#    (main, branch, branch, main), 6 runs each. Expected: step-io (time per step without the io timer) unchanged within +-1 %; the io
#    timer (the final save) +20..+100 ms per run (checksum pass + MPI_File_sync + fsync of a 74 MB file); time_per_step_s +0.1..+0.6 %.
# 4. mpicount, old (main) vs new (branch) library, same binary (main), x16 np 4 v7 keys 20 + 5 steps: which counts change. Expected:
#    Isend/Irecv calls drop by the self-sends of the agglomerated multigrid levels (Self_send > 0 in the new table), Gather and Scatter
#    bytes drop at the leaders (in place), Allreduce unchanged. pimpleFoam x16 np 4 (10 steps) with the new library: no Self_send.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a056-check-m4; mkdir -p $O; : > $O/commit.txt
git fetch -q -f results/a056.bundle aniruddh/A-056-robustness:refs/bundles/a056 refs/remotes/origin/main:refs/bundles/main56 2>&1 | tail -n 1
for v in a056:refs/bundles/a056:cfc4b3e main56:refs/bundles/main56:0c58ca0; do IFS=: read -r n ref c <<< "$v"
  [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n $ref
  git -C results/wt-$n checkout -q -f --detach $ref && git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
  case "$(git -C results/wt-$n rev-parse HEAD)" in $c*) ;; *) echo "wt-$n is not at $c"; exit 1 ;; esac
  cmake -S results/wt-$n/solvers/channel395 -B results/build-$n-c -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build-$n.log 2>&1 \
    && cmake --build results/build-$n-c -j 16 >> $O/build-$n.log 2>&1 || { echo "build $n failed"; tail -n 20 $O/build-$n.log; exit 1; }
  make -C results/wt-$n/bench/mpicount all > $O/mpicount-build-$n.log 2>&1 || { echo "mpicount build $n failed"; exit 1; }
done
echo "== ctest a056 $(date -u +%FT%TZ)"; ctest --test-dir results/build-a056-c --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"
grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log
make -C results/wt-a056/bench/mpicount test > $O/mpicount-test.log 2>&1; echo "mpicount test rc=$? $(tail -n 1 $O/mpicount-test.log)"
V7="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set time.cfl=1.0"
V8="$V7 --set momentum.reciprocal=true"
NODE="--set run.dims=auto --set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
MG=results/wt-main56/solvers/channel395/tools/make_grid.py
python3 $MG --nx 40 --ny 50 --nz 48 -o $O/grid-c1.dat > /dev/null
python3 $MG --nx 60 --ny 50 --nz 48 -o $O/grid-d1.dat > /dev/null
python3 $MG --nx 240 --ny 50 --nz 192 --lx 16 --lz 8 -o $O/grid-x16.dat > /dev/null
md5sum $O/grid-*.dat > $O/grids.md5
one() { local b=$1 tag=$2 st=$3 grid=$4; shift 4; local out=$O/run-$b-$tag
  OMP_NUM_THREADS=1 mpirun -n 4 --map-by pe-list=0,1,2,3:ordered $R/results/build-$b-c/channel395 -grid $grid -init laminar "$@" \
    -steps $st -warmup 5 -stats 1000000000 -log 1000000000 -save $st -out $out > $out.stdout 2>&1 || echo "run $b $tag rc=$?"; }
same() { cmp -s $O/run-$1/restart.bin $O/run-$2/restart.bin && echo IDENTICAL || echo DIFFERS; }
echo "== bitwise $(date -u +%FT%TZ)"
for b in main56 a056; do
  one $b c1 40 $O/grid-c1.dat $V7; one $b d1 40 $O/grid-d1.dat $V8; one $b x16 40 $O/grid-x16.dat $V7 $NODE
done
for m in c1 d1 x16; do echo "restart.bin $m (40 steps, np 4) branch vs main: $(same a056-$m main56-$m)"; done
sed -n '2,$p' $O/run-a056-c1/restart.txt | cut -c1-160
ls $O/run-a056-c1/ | grep -c '\.tmp$' | sed 's/^/tmp files left: /'
waitidle() { for i in $(seq 60); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && return 0; sleep 30; done; return 1; }
waitidle || { echo "machine not idle"; exit 1; }
echo "== timing start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for r in 1 2 3; do for b in main56 a056 a056 main56; do one $b t-$r-$RANDOM 305 $O/grid-x16.dat $V7 $NODE; done; done
echo "== timing end $(date -u +%FT%TZ)"
python3 - $O <<'PY'
import json, sys, statistics as st
from pathlib import Path
O = Path(sys.argv[1]); t = {}
for d in sorted(p for p in O.glob("run-*-t-*") if p.is_dir()):
    if not (d / "run.json").exists(): print("missing", d.name); continue
    j = json.load(open(d / "run.json")); b = d.name.split("-")[1]; res = j["results"]; tm = j["timers"]
    f = res["time_per_step_s"] * 1e3 / tm["step"]["mean"]
    t.setdefault(b, []).append((res["time_per_step_s"] * 1e3, tm["io"]["mean"] * f, tm["io"]["mean"] * f * (res["steps"] - 5)))
for b, v in sorted(t.items()):
    a = [x[0] for x in v]
    print(f"{b}: ms/step median {st.median(a):.3f} (n={len(v)}, {min(a):.3f}-{max(a):.3f}), io per step {st.median(x[1] for x in v):.4f} ms "
          f"(per run {st.median(x[2] for x in v):.1f} ms), step-io {st.median(x[0] - x[1] for x in v):.3f}")
if "a056" in t and "main56" in t:
    m = lambda v, q: st.median(x[q] for x in v)
    print(f"branch/main: step {m(t['a056'], 0) / m(t['main56'], 0):.4f}; step-io {st.median(x[0] - x[1] for x in t['a056']) / st.median(x[0] - x[1] for x in t['main56']):.4f}; "
          f"io per run {m(t['a056'], 2) - m(t['main56'], 2):+.1f} ms")
PY
echo "== mpicount $(date -u +%FT%TZ)"
for L in main56 a056; do
  mkdir -p $O/mpc-$L
  OMP_NUM_THREADS=1 mpirun -n 4 --map-by pe-list=0,1,2,3:ordered -x LD_PRELOAD=$R/results/wt-$L/bench/mpicount/libmpicount.so -x MPICOUNT_DIR=$O/mpc-$L \
    $R/results/build-main56-c/channel395 -grid $O/grid-x16.dat -init laminar $V7 $NODE -steps 25 -warmup 5 -stats 1000000000 -log 1000000000 \
    -save 1000000000 -out $O/mpc-$L/run > $O/mpc-$L.stdout 2>&1 || echo "mpicount $L rc=$?"
done
python3 - $O <<'PY'
import json, sys
from pathlib import Path
O = Path(sys.argv[1])
a, b = (json.load(open(O / f"mpc-{L}/mpicount.json"))["functions"] for L in ("main56", "a056"))
for k in sorted(set(a) | set(b)):
    ca, cb = a.get(k, {}).get("calls", {}).get("mean", 0), b.get(k, {}).get("calls", {}).get("mean", 0)
    ba, bb = a.get(k, {}).get("bytes", {}).get("mean", 0), b.get(k, {}).get("bytes", {}).get("mean", 0)
    flag = "" if (ca, ba) == (cb, bb) else "  <- changed"
    print(f"{k:12s} calls/rank old {ca:10.1f} new {cb:10.1f}   bytes/rank old {ba:14.0f} new {bb:14.0f}{flag}")
PY
mkdir -p $O/mpc-of
( cd results/wt-oftuned 2>/dev/null || cd results/wt-main56
  MPIRUN_FLAGS="--bind-to core --map-by core -x LD_PRELOAD=$R/results/wt-a056/bench/mpicount/libmpicount.so -x MPICOUNT_DIR=$O/mpc-of" \
    OF_TIMING_HYGIENE=1 SIZE=x16 bash cases/channel395/openfoam/run_baseline.sh 4 10 a056-mpc > $O/mpc-of.stdout 2>&1; echo "of mpicount rc=$?" )
python3 -c "import json,sys; f=json.load(open(sys.argv[1]))['functions']; print('pimpleFoam x16 np 4, new library: Self_send', f.get('Self_send', {}).get('calls', {}).get('mean', 0), 'Null_p2p', f.get('Null_p2p', {}).get('calls', {}).get('mean', 0), 'Isend', f.get('Isend', {}).get('calls', {}).get('mean', 0))" $O/mpc-of/mpicount.json
echo "end $(date -u +%FT%TZ)"
