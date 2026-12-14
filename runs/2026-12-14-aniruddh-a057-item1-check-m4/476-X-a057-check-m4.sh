#!/usr/bin/env bash
# A-057 item 1 (29b0d365 on main e3eb59a8): build -Werror (branch + main), full ctest (branch), bitwise restart.bin after 40 steps
# branch vs main on the fused path: stock 40x50x48, x4 80x50x96, x16 160x50x192 at np 1, 2, 4, variants fu (v7 keys + fused),
# bfu (+ both reciprocal keys), tffu (both keys + FP32 tendencies + fused), vtffu (v7 keys + FP32 tendencies + fused); plus the default
# (unfused) path branch vs main at np 4 (must be untouched).
# Timing (pre-registered to orch 2026-12-14 03:38 UTC, results/a057/prereg-item1.md): np 4 P-cores 0-3, OMP 1, both reciprocal keys,
# bF = fused (main), bF1 = fused (branch), tF = fused + tf32 (main), tF1 = fused + tf32 (branch); order bF bF1 tF tF1 tF1 tF bF1 bF x 3
# (6 each): x16 240x50x192 (run.dims auto, node alpha/beta; 300 + 5 steps), C1 40x50x48 (1505 + 5). lab-4, nothing else running.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a057-check-m4; mkdir -p $O; : > $O/commit.txt
git fetch -q -f results/a057.bundle aniruddh/A-057-fused-dead-r:refs/bundles/a057 refs/remotes/origin/main:refs/bundles/main57 2>&1 | tail -n 1
for v in a057:refs/bundles/a057:29b0d365 main57:refs/bundles/main57:e3eb59a8; do IFS=: read -r n ref c <<< "$v"
  [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n $ref
  git -C results/wt-$n checkout -q -f --detach $ref && git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
  case "$(git -C results/wt-$n rev-parse HEAD)" in $c*) ;; *) echo "wt-$n is not at $c"; exit 1 ;; esac
  cmake -S results/wt-$n/solvers/channel395 -B results/build-$n-c -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build-$n.log 2>&1 \
    && cmake --build results/build-$n-c -j 16 >> $O/build-$n.log 2>&1 || { echo "build $n failed"; tail -n 20 $O/build-$n.log; exit 1; }
done
echo "== ctest a057 $(date -u +%FT%TZ)"; ctest --test-dir results/build-a057-c --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"
grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log
V7="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set time.cfl=1.0"
BOTH="--set momentum.reciprocal=true --set projection.reciprocal=true"; FU="--set momentum.fused_stage=true"; TF="--set momentum.tendency_fp32=true"
NODE="--set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
MG=results/wt-main57/solvers/channel395/tools/make_grid.py
python3 $MG --nx 40 --ny 50 --nz 48 -o $O/grid-stock.dat > /dev/null
python3 $MG --nx 80 --ny 50 --nz 96 --lx 8 --lz 4 -o $O/grid-x4.dat > /dev/null
python3 $MG --nx 160 --ny 50 --nz 192 --lx 16 --lz 8 -o $O/grid-x16.dat > /dev/null
python3 $MG --nx 240 --ny 50 --nz 192 --lx 16 --lz 8 -o $O/grid-x16t.dat > /dev/null
md5sum $O/grid-*.dat > $O/grids.md5
bit() { local b=$1 tag=$2 np=$3 grid=$4; shift 4; local out=$O/run-$b-$tag
  OMP_NUM_THREADS=1 mpirun -n $np --map-by core --bind-to core $R/results/build-$b-c/channel395 -grid $grid -init laminar $V7 "$@" \
    -steps 40 -warmup 5 -stats 1000000000 -log 1000000000 -save 40 -out $out > $out.stdout 2>&1 || echo "run $b $tag rc=$?"; }
same() { cmp -s $O/run-$1/restart.bin $O/run-$2/restart.bin && echo IDENTICAL || echo DIFFERS; }
echo "== bitwise $(date -u +%FT%TZ)"
NI=0; ND=0
for m in stock x4 x16; do for np in 1 2 4; do
  for vv in "fu:$FU" "bfu:$BOTH $FU" "tffu:$BOTH $TF $FU" "vtffu:$TF $FU"; do k=${vv%%:*}; f=${vv#*:}
    bit main57 $m-$np-$k $np $O/grid-$m.dat $f; bit a057 $m-$np-$k $np $O/grid-$m.dat $f
    r=$(same a057-$m-$np-$k main57-$m-$np-$k); echo "$m np $np $k: a057 vs main restart.bin $r"
    [ "$r" = IDENTICAL ] && NI=$((NI+1)) || ND=$((ND+1)); done; done; done
bit main57 x16-4-def 4 $O/grid-x16.dat; bit a057 x16-4-def 4 $O/grid-x16.dat
echo "x16 np 4 default (unfused) path: a057 vs main restart.bin $(same a057-x16-4-def main57-x16-4-def)"
echo "BITWISE SUMMARY: fused-path pairs IDENTICAL $NI, DIFFERS $ND (of 36)"
grep -h "fused by k planes" $O/run-a057-x16-4-tffu.stdout | head -n 1 | cut -c1-160
waitidle() { for i in $(seq 60); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && return 0; sleep 30; done; return 1; }
waitidle || { echo "machine not idle"; exit 1; }
one() { local b=$1 tag=$2 st=$3 grid=$4; shift 4; local out=$O/run-$b-$tag
  OMP_NUM_THREADS=1 mpirun -n 4 --map-by pe-list=0,1,2,3:ordered $R/results/build-$b-c/channel395 -grid $grid -init laminar $V7 "$@" \
    -steps $st -warmup 5 -stats 1000000000 -log 1000000000 -save $st -out $out > $out.stdout 2>&1 || echo "run $b $tag rc=$?"; }
echo "== timing start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for sz in x16:305 c1:1510; do IFS=: read -r s st <<< "$sz"; g=$O/grid-stock.dat; x=""; [ $s = x16 ] && { g=$O/grid-x16t.dat; x="--set run.dims=auto $NODE"; }
  for r in 1 2 3; do for k in bF bF1 tF tF1 tF1 tF bF1 bF; do f="$FU"; b=main57
      case $k in bF1) b=a057;; tF) f="$TF $FU";; tF1) f="$TF $FU"; b=a057;; esac
      one $b t-$s-$r-$k-$RANDOM $st $g $BOTH $x $f; done; done; done
echo "== timing end $(date -u +%FT%TZ)"
python3 - $O <<'PY'
import json, sys, statistics as st
from pathlib import Path
O = Path(sys.argv[1]); t = {}
for d in sorted(p for p in O.glob("run-*-t-*") if p.is_dir()):
    if not (d / "run.json").exists(): print("missing", d.name); continue
    j = json.load(open(d / "run.json")); parts = d.name.split("-"); s, r, k = parts[-4], parts[-3], parts[-2]
    res = j["results"]; tm = j["timers"]; f = res["time_per_step_s"] * 1e3 / tm["step"]["mean"]
    t.setdefault((s, k), []).append((res["time_per_step_s"] * 1e3, tm["momentum"]["mean"] * f, tm["poisson"]["mean"] * f))
for (s, k), v in sorted(t.items()):
    a = [x[0] for x in v]
    print(f"{s} {k}: ms/step median {st.median(a):.3f} (n={len(v)}, {min(a):.3f}-{max(a):.3f}, spread {100 * (max(a) - min(a)) / st.median(a):.1f} %), "
          f"momentum {st.median(x[1] for x in v):.3f}, poisson {st.median(x[2] for x in v):.3f}")
for s in ("x16", "c1"):
    for u, f in (("bF", "bF1"), ("tF", "tF1")):
        if (s, u) in t and (s, f) in t:
            A, B = t[(s, u)], t[(s, f)]
            ov = "OVERLAP" if max(x[0] for x in B) >= min(x[0] for x in A) and max(x[0] for x in A) >= min(x[0] for x in B) else "separate"
            print(f"{s}: step {f}/{u} = {st.median(x[0] for x in B) / st.median(x[0] for x in A):.4f} (ranges {ov}); "
                  f"momentum {f}/{u} = {st.median(x[1] for x in B) / st.median(x[1] for x in A):.4f}")
PY
echo "end $(date -u +%FT%TZ)"
