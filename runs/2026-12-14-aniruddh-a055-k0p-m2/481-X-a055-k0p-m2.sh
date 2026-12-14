#!/usr/bin/env bash
# A-055 input, counts only (untimed), lab-2 (moved from d1: d1's queue is paused by the board-sensor safety STOP since 00:02 UTC): collectives per step vs p. Pre-registered to orch 2026-12-14 (results/a055/prereg-k0p.md).
# OpenFOAM pimpleFoam x16 (160x50x120), hygiene, harness defa82e0 (wt-oftuned), stock GAMG vs + processorAgglomerator masterCoarsest,
# np 2..64 (simple px 1 pz); ours x16 160x50x192 v7 keys on main e3eb59a8 at np 4/16/64 forced 2x2/4x4/8x8. mpicount (wt-oftuned's
# library, as the earlier OpenFOAM comm records), runs of 12 and 22 steps: per step = (22 - 12) / 10.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a055-k0p-m2; mkdir -p $O; : > $O/commit.txt
W=$R/results/wt-oftuned; L=$W/bench/mpicount/libmpicount.so
git -C $W log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
[ "$(git -C $W rev-parse --short=8 HEAD)" = defa82e0 ] || { echo "wt-oftuned is not at defa82e0"; exit 1; }
[ -f $L ] || make -C $W/bench/mpicount > $O/mpicount-build.log 2>&1 || { echo "mpicount build failed"; tail -n 20 $O/mpicount-build.log; exit 1; }
git fetch -q -f results/a057.bundle refs/remotes/origin/main:refs/bundles/main57 2>&1 | tail -n 1
[ -d results/wt-main57 ] || git worktree add -q --detach results/wt-main57 refs/bundles/main57
git -C results/wt-main57 checkout -q -f --detach refs/bundles/main57 && git -C results/wt-main57 log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
case "$(git -C results/wt-main57 rev-parse HEAD)" in e3eb59a8*) ;; *) echo "wt-main57 is not at e3eb59a8"; exit 1 ;; esac
cmake -S results/wt-main57/solvers/channel395 -B results/build-main57-c -DCMAKE_BUILD_TYPE=Release > $O/build-main57.log 2>&1 \
  && cmake --build results/build-main57-c -j 16 --target channel395 >> $O/build-main57.log 2>&1 || { echo "build failed"; tail -n 20 $O/build-main57.log; exit 1; }
# thermal guard: wait (up to 20 min) while the board sensor wmi5 (thermal.log field 8, written by the queue monitor) reads > 95 C
cool() { local i; for i in $(seq 40); do t=$(tail -n 1 $R/results/queue/thermal.log | awk '{print $8}'); [ "${t:-0}" -le 95 ] && return 0; echo "cool: wmi5 ${t} C, waiting $(date -u +%T)"; sleep 30; done; echo "cool: still hot, stopping"; exit 3; }
flags() { if [ "$1" -le 16 ]; then echo "--bind-to core --map-by core"; else echo "--map-by :OVERSUBSCRIBE --bind-to none"; fi; }
MC="system/fvSolution:solvers/p/processorAgglomerator=masterCoarsest"
echo "== OpenFOAM $(date -u +%FT%TZ)"
for np in 2 4 8 16 32 64; do
  case $np in 2) dn="2 1 1";; 4) dn="2 1 2";; 8) dn="4 1 2";; 16) dn="4 1 4";; 32) dn="8 1 4";; 64) dn="8 1 8";; esac
  for cf in stock mc; do fs=""; [ $cf = mc ] && fs="$MC"
    for st in 12 22; do tag=k0p-$cf-s$st; d=$O/of-$cf-np$np-s$st; mkdir -p $d; cool
      ( cd $W && FOAM_SET="$fs" DECOMP_N="$dn" OF_TIMING_HYGIENE=1 SIZE=x16 \
          MPIRUN_FLAGS="$(flags $np) -x LD_PRELOAD=$L -x MPICOUNT_DIR=$d" \
          bash cases/channel395/openfoam/run_baseline.sh $np $st $tag > $d/stdout.txt 2>&1 ) || echo "OF $cf np $np s$st rc=$?"
      C=$W/cases/channel395/openfoam/runs/$tag-np$np
      grep -E "Solving for p," $C/log.pimpleFoam | sed -E 's/.*No Iterations ([0-9]+).*/\1/' | awk '{s+=$1; n++} END {print s, n}' > $d/p_iters.txt
      cp $C/log.foamSet $d/ 2>/dev/null; grep -h "decomposition" $d/stdout.txt | head -n 1 > $d/decomp.txt
      [ $cf = mc ] && [ $st = 12 ] && [ $np = 2 ] && (cd $C && foamDictionary -entry solvers/pFinal -expand system/fvSolution > $O/pFinal-expanded-mc.txt 2>&1)
      cp $C/log.pimpleFoam $d/ 2>/dev/null; rm -rf "${C:?}"   # 960k-cell decomposed cases: keep the log, drop the fields
    done
  done; echo "OF np $np done $(date -u +%T)"
done
echo "== ours $(date -u +%FT%TZ)"
V7="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set time.cfl=1.0"
python3 results/wt-main57/solvers/channel395/tools/make_grid.py --nx 160 --ny 50 --nz 192 --lx 16 --lz 8 -o $O/grid-x16.dat > /dev/null
for np in 4 16 64; do case $np in 4) px=2;; 16) px=4;; 64) px=8;; esac
  for st in 12 22; do d=$O/ours-np$np-s$st; mkdir -p $d; cool
    OMP_NUM_THREADS=1 mpirun -n $np $(flags $np) -x LD_PRELOAD=$L -x MPICOUNT_DIR=$d $R/results/build-main57-c/channel395 -grid $O/grid-x16.dat \
      -init laminar $V7 --set run.px=$px -steps $st -warmup 2 -stats 1000000000 -log 1000000000 -save 1000000000 -out $d/run > $d/stdout.txt 2>&1 \
      || echo "ours np $np s$st rc=$?"
    grep -h "grid\|levels" $d/stdout.txt | head -n 3 | cut -c1-200 > $d/grid.txt
  done; echo "ours np $np done $(date -u +%T)"
done
python3 - $O <<'PY' | tee $O/summary.txt
import json, sys
from pathlib import Path
O = Path(sys.argv[1])
def calls(d):
    f = json.load(open(d / "mpicount.json"))["functions"]
    return {k: v["calls"]["mean"] for k, v in f.items()}
def per(a, b):
    ca, cb = calls(a), calls(b)
    return {k: (cb.get(k, 0) - ca.get(k, 0)) / 10 for k in set(ca) | set(cb)}
COLL = ("Allreduce", "Reduce", "Bcast", "Gather", "Gatherv", "Scatter", "Scatterv", "Allgather", "Allgatherv", "Alltoall", "Alltoallv", "Barrier", "Iallreduce")
def show(p):
    keys = {k.replace("MPI_", ""): v for k, v in p.items()}
    coll = sum(v for k, v in keys.items() if k in COLL)
    return keys, coll
print("per rank per step = (22-step run - 12-step run) / 10, mean over ranks")
print("OpenFOAM pimpleFoam x16 (160x50x120), hygiene")
for cf in ("stock", "mc"):
    for np in (2, 4, 8, 16, 32, 64):
        a, b = O / f"of-{cf}-np{np}-s12", O / f"of-{cf}-np{np}-s22"
        try:
            k, coll = show(per(a, b))
            ia, ib = (open(x / "p_iters.txt").read().split() for x in (a, b))
            it = (int(ib[0]) - int(ia[0])) / 10; ns = (int(ib[1]) - int(ia[1])) / 10
        except Exception as e:
            print(f"{cf:5s} np {np:2d}: missing ({e})"); continue
        print(f"{cf:5s} np {np:2d}: Allreduce {k.get('Allreduce', 0):7.1f}  collectives {coll:7.1f}  Isend {k.get('Isend', 0):7.1f}  "
              f"p GAMG iterations {it:6.1f} over {ns:4.1f} solves")
print("ours x16 160x50x192, v7 keys, forced grids; MG sends = Isend - 40")
for np in (4, 16, 64):
    try:
        k, coll = show(per(O / f"ours-np{np}-s12", O / f"ours-np{np}-s22"))
    except Exception as e:
        print(f"ours np {np}: missing ({e})"); continue
    print(f"ours np {np:2d}: Allreduce {k.get('Allreduce', 0):5.2f}  Gather {k.get('Gather', 0):5.2f}  Scatter {k.get('Scatter', 0):5.2f}  "
          f"Isend {k.get('Isend', 0):7.1f}  MG sends {k.get('Isend', 0) - 40:7.1f}  collectives {coll:6.2f}")
PY
echo "end $(date -u +%FT%TZ)"
