#!/usr/bin/env bash
# A-046 slice 2 (78a4d7d, on A-050 ffcbfbe): build -Werror, full ctest (test_m3 decomp tf32), restart.bin bitwise: branch default vs main
# 6dbc5ce (solvers/ = 7a16b0f; v7 keys, stock C1 np 4, 40 steps) and branch both-keys vs ffcbfbe both-keys. Then step time, b = v8 keys +
# momentum.reciprocal + projection.reciprocal, f = b + momentum.tendency_fp32, order b f f b x 3, np 4 on P-cores 0-3, OMP 1:
# x16 (240x50x192, lx 16, lz 8, run.dims auto, node alpha/beta as v8; 300 steps + 5 warm-up) and C1 base 40x50x48 (1505 + 5). lab-4.
# Pre-registered (task A-046 note, before this job): x16 np 4 momentum -20..-26 %, step -7..-9 %; C1 np 4 step within +-3 % (in cache).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a046-check-m4; mkdir -p $O; : > $O/commit.txt
git fetch -q -f results/a046.bundle aniruddh/A-046-fp32-tendencies:refs/bundles/a046 refs/remotes/origin/main:refs/bundles/main50 2>&1 | tail -n 1
for v in a046:refs/bundles/a046:78a4d7d a050h:refs/bundles/a046~1:ffcbfbe main50:refs/bundles/main50:6dbc5ce; do IFS=: read -r n ref c <<< "$v"
  [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n $ref
  git -C results/wt-$n checkout -q -f --detach $ref && git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
  case "$(git -C results/wt-$n rev-parse HEAD)" in $c*) ;; *) echo "wt-$n is not at $c"; exit 1 ;; esac
  cmake -S results/wt-$n/solvers/channel395 -B results/build-$n-c -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build-$n.log 2>&1 \
    && cmake --build results/build-$n-c -j 16 >> $O/build-$n.log 2>&1 || { echo "build $n failed"; tail -n 20 $O/build-$n.log; exit 1; }
done
echo "== ctest a046 $(date -u +%FT%TZ)"; ctest --test-dir results/build-a046-c --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"
grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log
grep -h "^PASS\|^FAIL" results/build-a046-c/test-out/m*-dtf*.log 2>/dev/null | sort | uniq -c | cut -c1-200
V7="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set time.cfl=1.0"
BOTH="--set momentum.reciprocal=true --set projection.reciprocal=true"
NODE="--set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
python3 results/wt-main50/solvers/channel395/tools/make_grid.py --nx 40 --ny 50 --nz 48 -o $O/grid-c1b.dat > /dev/null
python3 results/wt-main50/solvers/channel395/tools/make_grid.py --nx 240 --ny 50 --nz 192 --lx 16 --lz 8 -o $O/grid-x16.dat > /dev/null
md5sum $O/grid-*.dat > $O/grids.md5
one() { local b=$1 tag=$2 st=$3 grid=$4; shift 4; local out=$O/run-$b-$tag
  OMP_NUM_THREADS=1 mpirun -n 4 --map-by pe-list=0,1,2,3:ordered $R/results/build-$b-c/channel395 -grid $grid -init laminar $V7 "$@" \
    -steps $st -warmup 5 -stats 1000000000 -log 1000000000 -save $st -out $out > $out.stdout 2>&1 || echo "run $b $tag rc=$?"; }
one main50 def 40 $O/grid-c1b.dat; one a046 def 40 $O/grid-c1b.dat
echo "branch default vs main 6dbc5ce: restart.bin $(cmp -s $O/run-a046-def/restart.bin $O/run-main50-def/restart.bin && echo IDENTICAL || echo DIFFERS)"
one a050h both 40 $O/grid-c1b.dat $BOTH; one a046 both 40 $O/grid-c1b.dat $BOTH
echo "branch both keys vs ffcbfbe both keys: restart.bin $(cmp -s $O/run-a046-both/restart.bin $O/run-a050h-both/restart.bin && echo IDENTICAL || echo DIFFERS)"
one a046 tf 40 $O/grid-c1b.dat $BOTH --set momentum.tendency_fp32=true
grep -h "tendency_fp32\|RK tendencies" $O/run-a046-tf.stdout | head -n 2 | cut -c1-160
waitidle() { for i in $(seq 60); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && return 0; sleep 30; done; return 1; }
waitidle || { echo "machine not idle"; exit 1; }
echo "== timing start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for sz in x16:305 c1:1510; do IFS=: read -r s st <<< "$sz"; g=$O/grid-c1b.dat; x=""; [ $s = x16 ] && { g=$O/grid-x16.dat; x="--set run.dims=auto $NODE"; }
  for r in 1 2 3; do for k in b f f b; do f=""; [ $k = f ] && f="--set momentum.tendency_fp32=true"
    one a046 t-$s-$r-$k-$RANDOM $st $g $BOTH $x $f; done; done; done
echo "== timing end $(date -u +%FT%TZ)"
python3 - $O <<'PY'
import json, sys, statistics as st
from pathlib import Path
O = Path(sys.argv[1]); t = {}
for d in sorted(O.glob("run-a046-t-*")):
    if not (d / "run.json").exists(): print("missing", d.name); continue
    j = json.load(open(d / "run.json")); _, _, _, s, r, k, _ = d.name.split("-"); res = j["results"]; tm = j["timers"]
    f = res["time_per_step_s"] * 1e3 / tm["step"]["mean"]
    t.setdefault((s, k), []).append((res["time_per_step_s"] * 1e3, tm["momentum"]["mean"] * f, tm["halo"]["mean"] * f))
for (s, k), v in sorted(t.items()):
    a = [x[0] for x in v]
    print(f"{s} {k}: ms/step median {st.median(a):.3f} (n={len(v)}, {min(a):.3f}-{max(a):.3f}, spread {100 * (max(a) - min(a)) / st.median(a):.1f} %),"
          f" momentum {st.median(x[1] for x in v):.3f} ms/step, halo {st.median(x[2] for x in v):.3f}")
for s in ("x16", "c1"):
    if (s, "b") in t and (s, "f") in t:
        b, f = t[(s, "b")], t[(s, "f")]
        print(f"{s}: step f/b = {st.median(x[0] for x in f) / st.median(x[0] for x in b):.4f}; momentum f/b = {st.median(x[1] for x in f) / st.median(x[1] for x in b):.4f}")
PY
echo "end $(date -u +%FT%TZ)"
