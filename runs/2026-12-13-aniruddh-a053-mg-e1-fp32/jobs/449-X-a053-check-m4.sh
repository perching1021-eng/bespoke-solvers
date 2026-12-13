#!/usr/bin/env bash
# A-053 (96f2b99 on main 52785b5): build -Werror (branch + main), full ctest (test_mg 3k: FP32 e1 = FP64 phi = 0 + e1, bitwise, 1-8 ranks),
# restart.bin after 40 steps (C1 np 4): branch default (e1 on) vs main, e1 off vs main (v7 keys), and all four levers e1 on vs off.
# Timing (pre-registered in task A-053), np 4 P-cores 0-3, OMP 1, all = v8 keys + both reciprocal keys + tf32 + fused;
# arms e = all (mg_e1_fp32 default true), o = all + mg_e1_fp32=false; order e o o e x 3 (6 each):
# x16 240x50x192 (run.dims auto, v8 node alpha/beta; 300 + 5 steps), C1 40x50x48 (1505 + 5). lab-4.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a053-check-m4; mkdir -p $O; : > $O/commit.txt
git fetch -q -f results/a053.bundle aniruddh/A-053-mg-e1-fp32:refs/bundles/a053 refs/remotes/origin/main:refs/bundles/main53 2>&1 | tail -n 1
for v in a053:refs/bundles/a053:96f2b99 main53:refs/bundles/main53:52785b5; do IFS=: read -r n ref c <<< "$v"
  [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n $ref
  git -C results/wt-$n checkout -q -f --detach $ref && git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
  case "$(git -C results/wt-$n rev-parse HEAD)" in $c*) ;; *) echo "wt-$n is not at $c"; exit 1 ;; esac
  cmake -S results/wt-$n/solvers/channel395 -B results/build-$n-c -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build-$n.log 2>&1 \
    && cmake --build results/build-$n-c -j 16 >> $O/build-$n.log 2>&1 || { echo "build $n failed"; tail -n 20 $O/build-$n.log; exit 1; }
done
echo "== ctest a053 $(date -u +%FT%TZ)"; ctest --test-dir results/build-a053-c --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"
grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log
grep -h "A-053" results/build-a053-c/test-out/m2-mg*.log 2>/dev/null | sort | uniq -c | cut -c1-230
V7="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set time.cfl=1.0"
ALL="--set momentum.reciprocal=true --set projection.reciprocal=true --set momentum.tendency_fp32=true --set momentum.fused_stage=true"
OFF="--set poisson.mg_e1_fp32=false"
NODE="--set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
python3 results/wt-main53/solvers/channel395/tools/make_grid.py --nx 40 --ny 50 --nz 48 -o $O/grid-c1b.dat > /dev/null
python3 results/wt-main53/solvers/channel395/tools/make_grid.py --nx 240 --ny 50 --nz 192 --lx 16 --lz 8 -o $O/grid-x16.dat > /dev/null
md5sum $O/grid-*.dat > $O/grids.md5
one() { local b=$1 tag=$2 st=$3 grid=$4; shift 4; local out=$O/run-$b-$tag
  OMP_NUM_THREADS=1 mpirun -n 4 --map-by pe-list=0,1,2,3:ordered $R/results/build-$b-c/channel395 -grid $grid -init laminar $V7 "$@" \
    -steps $st -warmup 5 -stats 1000000000 -log 1000000000 -save $st -out $out > $out.stdout 2>&1 || echo "run $b $tag rc=$?"; }
same() { cmp -s $O/run-$1/restart.bin $O/run-$2/restart.bin && echo IDENTICAL || echo DIFFERS; }
G=$O/grid-c1b.dat
one main53 def 40 $G; one a053 def 40 $G; one a053 off 40 $G $OFF; one main53 all 40 $G $ALL; one a053 all 40 $G $ALL; one a053 alloff 40 $G $ALL $OFF
echo "branch default (e1 on) vs main 52785b5, v7 keys: restart.bin $(same a053-def main53-def)"
echo "e1 off vs main, v7 keys: restart.bin $(same a053-off main53-def)"
echo "all four levers, e1 on vs main: restart.bin $(same a053-all main53-all)"
echo "all four levers, e1 on vs off: restart.bin $(same a053-all a053-alloff)"
grep -h "poisson_mg_e1_fp32" $O/run-a053-all/run.json $O/run-a053-alloff/run.json | tr -s ' ' | head -n 2
waitidle() { for i in $(seq 60); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && return 0; sleep 30; done; return 1; }
waitidle || { echo "machine not idle"; exit 1; }
echo "== timing start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for sz in x16:305 c1:1510; do IFS=: read -r s st <<< "$sz"; g=$O/grid-c1b.dat; x=""; [ $s = x16 ] && { g=$O/grid-x16.dat; x="--set run.dims=auto $NODE"; }
  for r in 1 2 3; do for k in e o o e; do f=""; [ $k = o ] && f="$OFF"
      one a053 t-$s-$r-$k-$RANDOM $st $g $ALL $x $f; done; done; done
echo "== timing end $(date -u +%FT%TZ)"
python3 - $O <<'PY'
import json, sys, statistics as st
from pathlib import Path
O = Path(sys.argv[1]); t = {}
for d in sorted(p for p in O.glob("run-a053-t-*") if p.is_dir()):
    if not (d / "run.json").exists(): print("missing", d.name); continue
    j = json.load(open(d / "run.json")); _, _, _, s, r, k, _ = d.name.split("-"); res = j["results"]; tm = j["timers"]
    f = res["time_per_step_s"] * 1e3 / tm["step"]["mean"]
    t.setdefault((s, k), []).append((res["time_per_step_s"] * 1e3, tm["poisson_solve"]["mean"] * f, tm["poisson"]["mean"] * f,
                                     tm["io"]["mean"] * f, res["halo_bytes_per_step"]))
for (s, k), v in sorted(t.items()):
    a = [x[0] for x in v]
    print(f"{s} {k}: ms/step median {st.median(a):.3f} (n={len(v)}, {min(a):.3f}-{max(a):.3f}, spread {100 * (max(a) - min(a)) / st.median(a):.1f} %), "
          f"solve {st.median(x[1] for x in v):.3f}, poisson {st.median(x[2] for x in v):.3f}, step-io {st.median(x[0] - x[3] for x in v):.3f}, "
          f"halo B/step {st.median(x[4] for x in v):.0f}")
for s in ("x16", "c1"):
    if (s, "e") in t and (s, "o") in t:
        A, B = t[(s, "o")], t[(s, "e")]
        m = lambda v, q: st.median(x[q] for x in v)
        print(f"{s}: e/o step {m(B, 0) / m(A, 0):.4f}; solve {m(B, 1) / m(A, 1):.4f}; poisson {m(B, 2) / m(A, 2):.4f}; "
              f"step-io {st.median(x[0] - x[3] for x in B) / st.median(x[0] - x[3] for x in A):.4f}")
PY
echo "end $(date -u +%FT%TZ)"
