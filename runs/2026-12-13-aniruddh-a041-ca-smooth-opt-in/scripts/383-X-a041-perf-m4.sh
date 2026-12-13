#!/usr/bin/env bash
# A-041 on-node cost: poisson.mg_ca_smooth true vs false (branch tip db7adf6; A-039 stage 1 on in both), x16 (160x50x192) np 4 and np 8
# on P-cores (--map-by core --bind-to core; bench/machines/aniruddh-lab-12900k.md), v7 keys, 200 steps from laminar (warmup 20), ABBA
# interleaved x 3 rounds (6 runs per variant per np). Reports median and min time_per_step_s and mg_comm_s per step. Timing on one
# node: the 2-deep sweeps smooth the first ghost ring too (more flops) to save exchanges, so this is the cost side; the saving is at scale
# (messages, mpicount job 381). lab-4, slot X.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a041-perf-m4; mkdir -p $O
git fetch -q -f results/a041.bundle aniruddh/A-041-ca-smooth:refs/bundles/a041 2>&1 | tail -n 1
[ -d results/wt-a041 ] || git worktree add -q --detach results/wt-a041 refs/bundles/a041
git -C results/wt-a041 checkout -q -f --detach refs/bundles/a041 && git -C results/wt-a041 log --oneline -1 | cut -c1-100 | tee $O/commit.txt
[ "$(git -C results/wt-a041 rev-parse --short HEAD)" = db7adf6 ] || { echo "wt-a041 is not at db7adf6"; exit 1; }
W=$R/results/wt-a041; B=$R/results/build-a041-perf
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -n 20 $O/build.log; exit 1; }
python3 $W/solvers/channel395/tools/make_grid.py --nx 160 --ny 50 --nz 192 --lx 16 --lz 8 -o $O/grid-x16.dat > /dev/null
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
waitidle || { echo "machine not idle"; exit 1; }
echo "load $(cut -d' ' -f1-3 /proc/loadavg) start $(date -u +%FT%TZ)"
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set time.cfl=1.0 --set run.dims=auto"
one() { local np=$1 v=$2 rep=$3 out=$O/run-np$1-$2-$3
  OMP_NUM_THREADS=1 mpirun -n $np --bind-to core --map-by core $B/channel395 -grid $O/grid-x16.dat -init laminar $KEYS \
    --set poisson.mg_ca_smooth=$v -steps 200 -warmup 20 -stats 1000000000 -log 1000000000 -save 1000000000 -out $out > $out.stdout 2>&1 || echo "run np$np $v $rep rc=$?"; }
mpirun -n 8 --bind-to core --map-by core --report-bindings true > $O/bindings.txt 2>&1
for np in 4 8; do
  for rep in 1 2 3; do
    one $np false a$rep; one $np true a$rep; one $np true b$rep; one $np false b$rep
  done
  python3 - $O $np <<'ENDPY'
import json, sys, glob, statistics as st
O, np = sys.argv[1], sys.argv[2]
res = {}
for v in ("false", "true"):
    t, c = [], []
    for f in sorted(glob.glob(f"{O}/run-np{np}-{v}-*/run.json")):
        r = json.load(open(f))["results"]
        t.append(r["time_per_step_s"]); c.append(r["mg_comm_s"] / r["steps"])
    res[v] = (st.median(t), min(t), st.median(c), len(t), t)
    print(f"np {np} ca_smooth {v:5}: time/step median {res[v][0]*1e3:.2f} ms, min {res[v][1]*1e3:.2f} ms, mg_comm/step median {res[v][2]*1e3:.2f} ms (n={res[v][3]}; " + " ".join(f"{x*1e3:.2f}" for x in t) + ")")
print(f"np {np}: true/false median {res['true'][0]/res['false'][0]:.4f}, min {res['true'][1]/res['false'][1]:.4f}")
ENDPY
done
echo "load $(cut -d' ' -f1-3 /proc/loadavg) end $(date -u +%FT%TZ)"
