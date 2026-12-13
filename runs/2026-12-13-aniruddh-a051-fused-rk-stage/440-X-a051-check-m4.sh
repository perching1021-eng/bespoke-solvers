#!/usr/bin/env bash
# A-051 (c80c439, on A-046 9861106): build -Werror (branch + main 01e86a9), full ctest (test_m3 decomp fused), restart.bin after 40 steps (C1 np 4):
# branch default vs main; fused vs unfused (v7 keys; both reciprocal keys); fused+tf32 vs tf32 (expected to differ: R enters unrounded).
# Timing (pre-registered in task A-051), np 4 P-cores 0-3, OMP 1, b = v8 keys + both reciprocal keys, bF = b + fused, t = b + tf32, tF = t + fused,
# order b bF t tF tF t bF b x 3 (6 each): x16 240x50x192 (run.dims auto, v8 node alpha/beta; 300 + 5 steps), C1 40x50x48 (1505 + 5). lab-4.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a051-check-m4; mkdir -p $O; : > $O/commit.txt
git fetch -q -f results/a051.bundle aniruddh/A-051-fused-rk-stage:refs/bundles/a051 refs/remotes/origin/main:refs/bundles/main51 2>&1 | tail -n 1
for v in a051:refs/bundles/a051:c80c439 main51:refs/bundles/main51:01e86a9; do IFS=: read -r n ref c <<< "$v"
  [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n $ref
  git -C results/wt-$n checkout -q -f --detach $ref && git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
  case "$(git -C results/wt-$n rev-parse HEAD)" in $c*) ;; *) echo "wt-$n is not at $c"; exit 1 ;; esac
  cmake -S results/wt-$n/solvers/channel395 -B results/build-$n-c -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build-$n.log 2>&1 \
    && cmake --build results/build-$n-c -j 16 >> $O/build-$n.log 2>&1 || { echo "build $n failed"; tail -n 20 $O/build-$n.log; exit 1; }
done
echo "== ctest a051 $(date -u +%FT%TZ)"; ctest --test-dir results/build-a051-c --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"
grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log
grep -h "^PASS\|^FAIL" results/build-a051-c/test-out/m*-dfu*.log results/build-a051-c/test-out/m*-dftf*.log 2>/dev/null | sort | uniq -c | cut -c1-200
V7="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set time.cfl=1.0"
BOTH="--set momentum.reciprocal=true --set projection.reciprocal=true"; FU="--set momentum.fused_stage=true"; TF="--set momentum.tendency_fp32=true"
NODE="--set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
python3 results/wt-main51/solvers/channel395/tools/make_grid.py --nx 40 --ny 50 --nz 48 -o $O/grid-c1b.dat > /dev/null
python3 results/wt-main51/solvers/channel395/tools/make_grid.py --nx 240 --ny 50 --nz 192 --lx 16 --lz 8 -o $O/grid-x16.dat > /dev/null
md5sum $O/grid-*.dat > $O/grids.md5
one() { local b=$1 tag=$2 st=$3 grid=$4; shift 4; local out=$O/run-$b-$tag
  OMP_NUM_THREADS=1 mpirun -n 4 --map-by pe-list=0,1,2,3:ordered $R/results/build-$b-c/channel395 -grid $grid -init laminar $V7 "$@" \
    -steps $st -warmup 5 -stats 1000000000 -log 1000000000 -save $st -out $out > $out.stdout 2>&1 || echo "run $b $tag rc=$?"; }
same() { cmp -s $O/run-$1/restart.bin $O/run-$2/restart.bin && echo IDENTICAL || echo DIFFERS; }
G=$O/grid-c1b.dat
one main51 def 40 $G; one a051 def 40 $G; one a051 fu 40 $G $FU; one a051 both 40 $G $BOTH; one a051 bothfu 40 $G $BOTH $FU
one a051 tf 40 $G $BOTH $TF; one a051 tffu 40 $G $BOTH $TF $FU
echo "branch default vs main 01e86a9: restart.bin $(same a051-def main51-def)"
echo "fused vs unfused, v7 keys (FP64): restart.bin $(same a051-fu a051-def)"
echo "fused vs unfused, both reciprocal keys (FP64): restart.bin $(same a051-bothfu a051-both)"
echo "fused vs unfused, both keys + tf32: restart.bin $(same a051-tffu a051-tf) (expected DIFFERS)"
python3 - $O <<'PY'
import sys
from pathlib import Path
O = Path(sys.argv[1])
def rd(t): return (O / f"run-a051-{t}" / "restart.bin").read_bytes()
for a, b in (("tffu", "tf"), ("tf", "both")):
    x, y = rd(a), rd(b)
    if len(x) != len(y): print(a, b, "sizes differ"); continue
    print(f"{a} vs {b}: {sum(1 for p, q in zip(x, y) if p != q)} of {len(x)} bytes differ")
PY
grep -h "fused by k planes" $O/run-a051-tffu.stdout | head -n 1 | cut -c1-160
waitidle() { for i in $(seq 60); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && return 0; sleep 30; done; return 1; }
waitidle || { echo "machine not idle"; exit 1; }
echo "== timing start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for sz in x16:305 c1:1510; do IFS=: read -r s st <<< "$sz"; g=$O/grid-c1b.dat; x=""; [ $s = x16 ] && { g=$O/grid-x16.dat; x="--set run.dims=auto $NODE"; }
  for r in 1 2 3; do for k in b bF t tF tF t bF b; do f=""
      case $k in bF) f="$FU";; t) f="$TF";; tF) f="$TF $FU";; esac
      one a051 t-$s-$r-$k-$RANDOM $st $g $BOTH $x $f; done; done; done
echo "== timing end $(date -u +%FT%TZ)"
python3 - $O <<'PY'
import json, sys, statistics as st
from pathlib import Path
O = Path(sys.argv[1]); t = {}
for d in sorted(p for p in O.glob("run-a051-t-*") if p.is_dir()):
    if not (d / "run.json").exists(): print("missing", d.name); continue
    j = json.load(open(d / "run.json")); _, _, _, s, r, k, _ = d.name.split("-"); res = j["results"]; tm = j["timers"]
    f = res["time_per_step_s"] * 1e3 / tm["step"]["mean"]
    t.setdefault((s, k), []).append((res["time_per_step_s"] * 1e3, tm["momentum"]["mean"] * f))
for (s, k), v in sorted(t.items()):
    a = [x[0] for x in v]
    print(f"{s} {k}: ms/step median {st.median(a):.3f} (n={len(v)}, {min(a):.3f}-{max(a):.3f}, spread {100 * (max(a) - min(a)) / st.median(a):.1f} %), momentum {st.median(x[1] for x in v):.3f}")
for s in ("x16", "c1"):
    for u, f in (("b", "bF"), ("t", "tF"), ("b", "tF")):
        if (s, u) in t and (s, f) in t:
            A, B = t[(s, u)], t[(s, f)]
            print(f"{s}: step {f}/{u} = {st.median(x[0] for x in B) / st.median(x[0] for x in A):.4f}; momentum {f}/{u} = {st.median(x[1] for x in B) / st.median(x[1] for x in A):.4f}")
PY
echo "end $(date -u +%FT%TZ)"
