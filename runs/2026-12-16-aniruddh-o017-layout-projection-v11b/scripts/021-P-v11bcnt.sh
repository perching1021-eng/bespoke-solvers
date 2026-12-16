#!/usr/bin/env bash
#QUEUE after=020-P-a071-check3
# A-072 (v11b) input (2b), counts only (untimed), host6 slot P (package 0), no gate (orch HUMAN DECISION 07:10/07:16 UTC 16 Dec).
# Pre-registration: results/v11b/prereg-v11b.md (to orch 07:22 UTC) + addendum (07:26 UTC): ours D1 x16 240x50x192 (Lx 16, Lz 8),
# main f2e2835a, v9 keys + projection.reciprocal, momentum.tendency_fp32, momentum.fused_stage true; forced px x pz 2x2/4x4/8x8
# at np 4/16/64 (oversubscribed on package 0; counts do not depend on speed); runs of 12 and 22 steps, per step = (22 - 12)/10
# (a055-k0p-m2's method); poisson.mg_max_cycles 2 and 1: MG per cycle = (c2 - c1)/3 per step, non-MG plan = 2 c1 - c2.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env.sh
set -u
MAIN=f2e2835a95; O=$R/results/v11bcnt-h6; W=$R/results/wt-v11b; B=$R/results/build-v11b
mkdir -p $O; exec > >(tee -a $O/job.log) 2>&1
echo "== start $(date -u +%FT%TZ) load $(cut -d' ' -f1-3 /proc/loadavg) slot ${QSLOT:-?} cpus ${QCPUS:-?}"
CPUS=${QCPUS:?}
[ -d $W ] || git worktree add -q --detach $W refs/bundles/main-a071b
git -C $W checkout -q -f --detach refs/bundles/main-a071b && git -C $W clean -q -fd solvers bench
case "$(git -C $W rev-parse HEAD)" in $MAIN*) ;; *) echo "wt-v11b is not at $MAIN"; exit 1 ;; esac
git -C $W log --oneline -1 | cut -c1-120 | tee $O/commit.txt
nice make -C $W/bench/mpicount libmpicount.so > $O/mpicount-build.log 2>&1 || { echo "mpicount build failed"; tail -n 20 $O/mpicount-build.log; exit 1; }
L=$W/bench/mpicount/libmpicount.so
rm -rf $B; nice cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release > $O/build.log 2>&1 \
  && nice cmake --build $B -j 8 --target channel395 >> $O/build.log 2>&1 || { echo "build failed"; tail -n 20 $O/build.log; exit 1; }
echo "build ok $(date -u +%T)"
# every rank confined to the slot's CPUs by taskset (mpirun ignores the job's taskset); oversubscription flag probed
OV="--map-by :OVERSUBSCRIBE"
mpirun -n 64 $OV --bind-to none taskset -c $CPUS true > $O/probe.txt 2>&1 || { OV="--oversubscribe"; mpirun -n 64 $OV --bind-to none taskset -c $CPUS true >> $O/probe.txt 2>&1 || { echo "oversubscribe probe failed"; tail -n 5 $O/probe.txt; exit 1; }; }
mpirun -n 4 $OV --bind-to none taskset -c $CPUS bash -c 'echo "rank $OMPI_COMM_WORLD_RANK cpus $(grep Cpus_allowed_list /proc/self/status | cut -f2)"' | sort | tee -a $O/probe.txt
echo "flags: $OV --bind-to none taskset -c $CPUS"
V9="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_precision=mixed --set time.cfl=1.0 --set momentum.reciprocal=true --set projection.reciprocal=true --set momentum.tendency_fp32=true --set momentum.fused_stage=true"
python3 $W/solvers/channel395/tools/make_grid.py --nx 240 --ny 50 --nz 192 --lx 16 --lz 8 -o $O/grid-d1x16.dat > /dev/null
for cyc in 2 1; do for np in 4 16 64; do case $np in 4) q=2;; 16) q=4;; 64) q=8;; esac
  for st in 12 22; do d=$O/ours-c$cyc-np$np-s$st; rm -rf $d; mkdir -p $d
    OMP_NUM_THREADS=1 timeout 3600 nice mpirun -n $np $OV --bind-to none taskset -c $CPUS env LD_PRELOAD=$L MPICOUNT_DIR=$d \
      $B/channel395 -grid $O/grid-d1x16.dat -init laminar $V9 --set poisson.mg_max_cycles=$cyc --set run.px=$q --set run.dims=1,$q \
      -steps $st -warmup 2 -stats 1000000000 -log 1000000000 -save 1000000000 -out $d/run > $d/stdout.txt 2>&1 \
      || echo "ours c$cyc np $np s$st rc=$?"
    grep -h "grid\|levels\|dims\|decomp" $d/stdout.txt | head -n 4 | cut -c1-200 > $d/grid.txt
  done; echo "c$cyc np $np done $(date -u +%T)"
done; done
python3 - $O <<'PY' | tee $O/summary.txt
import json, sys
from pathlib import Path
O = Path(sys.argv[1])
COLL = ("Allreduce", "Reduce", "Bcast", "Gather", "Gatherv", "Scatter", "Scatterv", "Allgather", "Allgatherv", "Alltoall", "Alltoallv",
        "Barrier", "Iallreduce")
def fn(d):
    return {k.replace("MPI_", ""): v for k, v in json.load(open(d / "mpicount.json"))["functions"].items()}
def per(c, np, key, stat, what="calls"):
    a, b = fn(O / f"ours-c{c}-np{np}-s12"), fn(O / f"ours-c{c}-np{np}-s22")
    g = lambda f: f.get(key, {}).get(what, {}).get(stat, 0.0)
    return (g(b) - g(a)) / 10
print("ours D1 x16 240x50x192, v9 keys + the three keys, main f2e2835a, forced q x q; per rank per step = (22-step - 12-step)/10")
print("MG per cycle = (c2 - c1)/3; MG per step (2 cycles x 3 solves) = 2 (c2 - c1); non-MG = 2 c1 - c2")
for np in (4, 16, 64):
    try:
        r = {}
        for c in (2, 1):
            r[c] = {s: per(c, np, "Isend", s) for s in ("min", "mean", "max")}
            r[c].update({"bmean": per(c, np, "Isend", "mean", "bytes"), "bmax": per(c, np, "Isend", "max", "bytes")})
            r[c]["coll"] = sum(per(c, np, k, "mean") for k in COLL)
            r[c].update({k: per(c, np, k, "max") for k in ("Allreduce", "Gather", "Scatter", "Irecv", "Send", "Recv")})
    except Exception as e:
        print(f"np {np}: missing ({e})"); continue
    for c in (2, 1):
        x = r[c]
        print(f"np {np:2d} c{c}: Isend min/mean/max {x['min']:7.1f} {x['mean']:7.1f} {x['max']:7.1f}  Isend bytes mean/max {x['bmean']:11.0f} "
              f"{x['bmax']:11.0f}  Allreduce {x['Allreduce']:5.2f}  Gather {x['Gather']:5.2f}  Scatter {x['Scatter']:5.2f}  Irecv {x['Irecv']:7.1f}  "
              f"Send {x['Send']:5.1f}  Recv {x['Recv']:5.1f}  collectives(mean) {x['coll']:6.2f}")
    for s, lab in (("mean", "mean"), ("max", "max (busiest)")):
        mg = 2 * (r[2][s] - r[1][s]); non = 2 * r[1][s] - r[2][s]
        print(f"np {np:2d} {lab:13s}: MG sends per step {mg:7.1f} (per cycle {mg / 6:6.2f})  non-MG sends {non:6.1f}")
    for s in ("bmean", "bmax"):
        mg = 2 * (r[2][s] - r[1][s]); non = 2 * r[1][s] - r[2][s]
        print(f"np {np:2d} bytes {s[1:]:4s}: MG bytes per step {mg:11.0f}  non-MG bytes {non:11.0f}")
PY
echo "== done $(date -u +%FT%TZ) load $(cut -d' ' -f1-3 /proc/loadavg)"
