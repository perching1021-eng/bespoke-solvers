#!/usr/bin/env bash
# Diagnostic (task A-052 follow-up, no prediction to test): per-kernel split of the multigrid solve (poisson.mg_timers, A-020; +~3.6 % overhead,
# so these runs are not timing evidence) at the current best config: c80c439, v8 keys + both reciprocal keys + tf32 + fused, V(2,1)x2.
# np 4 P-cores 0-3, OMP 1; x16 240x50x192 (run.dims auto, v8 node alpha/beta; 300 + 5 steps) and C1 40x50x48 (1505 + 5), 3 repeats each. lab-4.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/mgsplit-m4; mkdir -p $O; : > $O/commit.txt
n=a051; git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
case "$(git -C results/wt-$n rev-parse HEAD)" in c80c439*) ;; *) echo "wt-$n is not at c80c439"; exit 1 ;; esac
[ -x results/build-$n-c/channel395 ] || { echo "no build"; exit 1; }
V8="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set time.cfl=1.0"
ALL="--set momentum.reciprocal=true --set projection.reciprocal=true --set momentum.tendency_fp32=true --set momentum.fused_stage=true --set poisson.mg_timers=true"
NODE="--set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
python3 results/wt-$n/solvers/channel395/tools/make_grid.py --nx 40 --ny 50 --nz 48 -o $O/grid-c1b.dat > /dev/null
python3 results/wt-$n/solvers/channel395/tools/make_grid.py --nx 240 --ny 50 --nz 192 --lx 16 --lz 8 -o $O/grid-x16.dat > /dev/null
one() { local tag=$1 st=$2 grid=$3; shift 3; local out=$O/run-$tag
  OMP_NUM_THREADS=1 mpirun -n 4 --map-by pe-list=0,1,2,3:ordered $R/results/build-$n-c/channel395 -grid $grid -init laminar $V8 $ALL "$@" \
    -steps $st -warmup 5 -stats 1000000000 -log 1000000000 -save 1000000000 -out $out > $out.stdout 2>&1 || echo "run $tag rc=$?"; }
waitidle() { for i in $(seq 60); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && return 0; sleep 30; done; return 1; }
waitidle || { echo "machine not idle"; exit 1; }
echo "== start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for r in 1 2 3; do one x16-$r 305 $O/grid-x16.dat --set run.dims=auto $NODE; one c1-$r 1510 $O/grid-c1b.dat; done
python3 - $O <<'PY'
import json, sys, statistics as st
from pathlib import Path
O = Path(sys.argv[1])
for s in ("x16", "c1"):
    rows = []
    for d in sorted(O.glob(f"run-{s}-*")):
        if not (d / "run.json").exists(): continue
        j = json.load(open(d / "run.json")); res = j["results"]
        ks = {k[5:-2]: v for k, v in res.items() if k.startswith("mg_k_") and k.endswith("_s") and not k.endswith("_max_s")}
        tot = res["mg_solve_s"]; rows.append({k: v / tot for k, v in ks.items()})
    if rows:
        print(s, "solve shares (median of", len(rows), "):", {k: round(st.median(r[k] for r in rows), 3) for k in rows[0]})
PY
echo "end $(date -u +%FT%TZ)"
