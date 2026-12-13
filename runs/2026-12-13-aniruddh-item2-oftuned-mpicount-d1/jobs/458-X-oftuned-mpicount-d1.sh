#!/usr/bin/env bash
# External review ITEM 2 (pre-registered "then" item): MPI calls per step of pimpleFoam at x16 np 4 for the hygiene stock C0 (1 2 2), D* (2 1 2),
# and the accuracy candidates C4 (pFinal relTol 0.05), C9 (C4 + GAMG DIC), C8 (nCorrectors 1) on D*. The review claims allreduces
# 395 -> 25-35 per step for tuned. Untimed (mpicount LD_PRELOAD), d1. Long/short pair (60 and 20 steps) cancels start-up:
# per step = (long - short) / 40. Harness 9e781b2 (wt-oftuned), the same build of mpicount as the o008/o014 comm records.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/oftuned-mpicount-d1; mkdir -p $O; : > $O/commit.txt
git fetch -q -f results/oftuned.bundle aniruddh/O-018-of-tuned-harness:refs/bundles/oftuned 2>&1 | tail -n 1
n=oftuned; [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n refs/bundles/oftuned
git -C results/wt-$n checkout -q -f --detach refs/bundles/oftuned && git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
[ "$(git -C results/wt-$n rev-parse --short=7 HEAD)" = 9e781b2 ] || { echo "wt-$n is not at 9e781b2"; exit 1; }
W=$R/results/wt-$n; M=aniruddh-lab-12900k
make -C $W/bench/mpicount > $O/mpicount-build.log 2>&1 || { echo "mpicount build failed"; tail -n 20 $O/mpicount-build.log; exit 1; }
FV=system/fvSolution
C4="$FV:solvers/pFinal/relTol=0.05"; C7="$FV:solvers/p/smoother=DIC;$FV:solvers/pFinal/smoother=DIC"; C8="$FV:PIMPLE/nCorrectors=1"
one() { local id=$1 dn=$2 fs=$3
  for st in 20 60; do
    (cd $W && FOAM_SET="$fs" DECOMP_N="$dn" python3 bench/run_scaling.py --parser openfoam --warmup 0 --machine $M --slug oftuned-mpi-$id-s$st \
      --np 4 --threads 1 --repeats 1 --mpicount --outdir $O/$id-s$st --question "ITEM 2 mpicount $id: pimpleFoam x16 np 4, ($dn), [$fs], $st steps, hygiene 1" \
      --cmd "OF_TIMING_HYGIENE=1 SIZE=x16 MPIRUN_FLAGS='--bind-to core --map-by core' cases/channel395/openfoam/run_baseline.sh {np} $st mpi-$id" > $O/$id-s$st.log 2>&1 || echo "$id s$st FAILED")
  done; echo "$id done $(date -u +%T)"; }
echo "== start $(date -u +%FT%TZ)"
one C0 "1 2 2" ""; one Dstar "2 1 2" ""; one C4 "2 1 2" "$C4"; one C9 "2 1 2" "$C4;$C7"; one C8 "2 1 2" "$C8"
python3 - $O <<'PY' | tee $O/summary.txt
import json, sys
from pathlib import Path
O = Path(sys.argv[1])
def fn(d):
    r = json.load(open(O / d / "record/record.json")); m = r["points"][0]["median_run"]["mpi"]
    return {k: v["calls"]["mean"] for k, v in m["functions"].items()}, {k: v["bytes"]["mean"] for k, v in m["functions"].items()}
print("pimpleFoam x16 np 4, per rank per step = (60-step run - 20-step run) / 40 (mean over ranks)")
for id in ("C0", "Dstar", "C4", "C9", "C8"):
    try:
        (cl, bl), (cs, bs) = fn(f"{id}-s60"), fn(f"{id}-s20")
    except Exception as e:
        print(id, "missing", e); continue
    per = {k: (cl.get(k, 0) - cs.get(k, 0)) / 40 for k in set(cl) | set(cs)}
    byt = {k: (bl.get(k, 0) - bs.get(k, 0)) / 40 for k in set(bl) | set(bs)}
    top = sorted(per.items(), key=lambda kv: -kv[1])[:6]
    print(f"{id:6s} Allreduce {per.get('MPI_Allreduce', 0):7.1f}/step; " + ", ".join(f"{k} {v:.1f}" for k, v in top) +
          f"; total bytes/step {sum(byt.values()) / 1e6:.3f} MB")
PY
echo "end $(date -u +%FT%TZ)"
