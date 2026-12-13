#!/usr/bin/env bash
# A-052 (config probe, pre-registered in task A-052): V(1,1)x2 multigrid (poisson.mg_pre=1) vs V(2,1)x2, both on c80c439 (A-051 PR tree) with
# v8 keys + both reciprocal keys + momentum.tendency_fp32 + momentum.fused_stage. np 4 P-cores 0-3, OMP 1; order A B B A x 3 (6 each):
# x16 240x50x192 (run.dims auto, v8 node alpha/beta; 300 + 5 steps) and C1 40x50x48 (1505 + 5). lab-4. A = V(2,1)x2 (tF), B = V(1,1)x2 (tF11).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a052-time-m4; mkdir -p $O; : > $O/commit.txt
git fetch -q -f results/a051.bundle aniruddh/A-051-fused-rk-stage:refs/bundles/a051 2>&1 | tail -n 1
n=a051; [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n refs/bundles/a051
git -C results/wt-$n checkout -q -f --detach refs/bundles/a051 && git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
case "$(git -C results/wt-$n rev-parse HEAD)" in c80c439*) ;; *) echo "wt-$n is not at c80c439"; exit 1 ;; esac
cmake -S results/wt-$n/solvers/channel395 -B results/build-$n-c -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 \
  && cmake --build results/build-$n-c -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -n 20 $O/build.log; exit 1; }
V8="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set time.cfl=1.0"
ALL="--set momentum.reciprocal=true --set projection.reciprocal=true --set momentum.tendency_fp32=true --set momentum.fused_stage=true"
NODE="--set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
python3 results/wt-$n/solvers/channel395/tools/make_grid.py --nx 40 --ny 50 --nz 48 -o $O/grid-c1b.dat > /dev/null
python3 results/wt-$n/solvers/channel395/tools/make_grid.py --nx 240 --ny 50 --nz 192 --lx 16 --lz 8 -o $O/grid-x16.dat > /dev/null
md5sum $O/grid-*.dat > $O/grids.md5
one() { local tag=$1 st=$2 grid=$3; shift 3; local out=$O/run-$tag
  OMP_NUM_THREADS=1 mpirun -n 4 --map-by pe-list=0,1,2,3:ordered $R/results/build-$n-c/channel395 -grid $grid -init laminar $V8 $ALL "$@" \
    -steps $st -warmup 5 -stats 1000000000 -log 1000000000 -save $st -out $out > $out.stdout 2>&1 || echo "run $tag rc=$?"; }
waitidle() { for i in $(seq 60); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && return 0; sleep 30; done; return 1; }
waitidle || { echo "machine not idle"; exit 1; }
echo "== timing start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for sz in x16:305 c1:1510; do IFS=: read -r s st <<< "$sz"; g=$O/grid-c1b.dat; x=""; [ $s = x16 ] && { g=$O/grid-x16.dat; x="--set run.dims=auto $NODE"; }
  for r in 1 2 3; do for k in A B B A; do f=""; [ $k = B ] && f="--set poisson.mg_pre=1"
    one t-$s-$r-$k-$RANDOM $st $g $x $f; done; done; done
echo "== timing end $(date -u +%FT%TZ)"
python3 - $O <<'PY'
import json, sys, statistics as st
from pathlib import Path
O = Path(sys.argv[1]); t = {}
for d in sorted(p for p in O.glob("run-t-*") if p.is_dir()):
    if not (d / "run.json").exists(): print("missing", d.name); continue
    j = json.load(open(d / "run.json")); _, _, s, r, k, _ = d.name.split("-"); res = j["results"]; tm = j["timers"]
    f = res["time_per_step_s"] * 1e3 / tm["step"]["mean"]
    t.setdefault((s, k), []).append((res["time_per_step_s"] * 1e3, tm["poisson_solve"]["mean"] * f, res["halo_msgs_per_step"], j["config"].get("poisson.mg_pre")))
for (s, k), v in sorted(t.items()):
    a = [x[0] for x in v]
    print(f"{s} {k}: ms/step median {st.median(a):.3f} (n={len(v)}, {min(a):.3f}-{max(a):.3f}, spread {100 * (max(a) - min(a)) / st.median(a):.1f} %), poisson_solve {st.median(x[1] for x in v):.3f}, halo msgs/step {st.median(x[2] for x in v):.1f}, mg_pre {v[0][3]}")
for s in ("x16", "c1"):
    if (s, "A") in t and (s, "B") in t:
        A, B = t[(s, "A")], t[(s, "B")]
        print(f"{s}: step B/A = {st.median(x[0] for x in B) / st.median(x[0] for x in A):.4f}; poisson_solve B/A = {st.median(x[1] for x in B) / st.median(x[1] for x in A):.4f}")
PY
echo "end $(date -u +%FT%TZ)"
