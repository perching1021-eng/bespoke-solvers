#!/usr/bin/env bash
# External review ITEM 2 screen (pre-registered: results/oftuned/prereg-item2.md, amended to lab-2 before any result). Harness:
# branch aniruddh/O-018-of-tuned-harness 9e781b2 (hygiene mode default on + FOAM_SET + DECOMP_N). pimpleFoam time per step, 3 repeats,
# x16 (25 steps) and stock (420 steps), warmup 5, pinned --bind-to core --map-by core, cool-down <= 50 C before each config.
# A: decomposition at np 4 (C0-C3) -> D*; B: on D*, C4 pFinal relTol 0.05, C5 0.01, C6 GAMG directSolveCoarsest + nCellsInCoarsestLevel 50,
# C7 GAMG smoother DIC, C8 nCorrectors 1; C9 = D* + C4 + the faster of C6/C7 if it beat D* by > 2 % at x16 np 4; C: np 2 decompositions.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/oftuned-screen-m2; mkdir -p $O; : > $O/commit.txt
git fetch -q -f results/oftuned.bundle aniruddh/O-018-of-tuned-harness:refs/bundles/oftuned 2>&1 | tail -n 1
n=oftuned; [ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n refs/bundles/oftuned
git -C results/wt-$n checkout -q -f --detach refs/bundles/oftuned && git -C results/wt-$n log --oneline -1 | cut -c1-100 | tee -a $O/commit.txt
[ "$(git -C results/wt-$n rev-parse --short=7 HEAD)" = 9e781b2 ] || { echo "wt-$n is not at 9e781b2"; exit 1; }
W=$R/results/wt-$n; M=aniruddh-lab-12900k-2
. $W/bench/thermal.sh
FV=system/fvSolution
declare -A SET=(
  [C4]="$FV:solvers/pFinal/relTol=0.05"
  [C5]="$FV:solvers/pFinal/relTol=0.01"
  [C6]="$FV:solvers/p/directSolveCoarsest=true;$FV:solvers/p/nCellsInCoarsestLevel=50;$FV:solvers/pFinal/directSolveCoarsest=true;$FV:solvers/pFinal/nCellsInCoarsestLevel=50"
  [C7]="$FV:solvers/p/smoother=DIC;$FV:solvers/pFinal/smoother=DIC"
  [C8]="$FV:PIMPLE/nCorrectors=1"
)
waitidle() { for i in $(seq 60); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && return 0; sleep 30; done; return 1; }
one() { local id=$1 np=$2 dn=$3 fs=$4
  thermal_wait 50 600 > /dev/null 2>&1; waitidle
  for sz in x16:25 stock:420; do IFS=: read -r s st <<< "$sz"
    (cd $W && FOAM_SET="$fs" DECOMP_N="$dn" python3 bench/run_scaling.py --parser openfoam --warmup 5 --machine $M --slug oftuned-$id-$s-np$np \
      --np $np --threads 1 --repeats 3 --outdir $O/$id-$s-np$np --question "ITEM 2 screen $id: pimpleFoam $s np $np, decomposition ($dn), FOAM_SET [$fs], hygiene 1" \
      --cmd "OF_TIMING_HYGIENE=1 SIZE=$s MPIRUN_FLAGS='--bind-to core --map-by core' cases/channel395/openfoam/run_baseline.sh {np} $st screen-$s" > $O/$id-$s-np$np.log 2>&1 || echo "$id $s np$np FAILED")
  done
  echo "$id np$np ($dn) [$fs]: x16 $(med $O/$id-x16-np$np) s, stock $(med $O/$id-stock-np$np) s  $(date -u +%T)"; }
med() { python3 -c "import json,sys; r=json.load(open('$1/record/record.json')); print(round(r['points'][0]['median_time_per_step_s'], 5))" 2>/dev/null || echo NA; }
echo "== A: decomposition np 4 $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
one C0 4 "1 2 2" ""; one C1 4 "1 1 4" ""; one C2 4 "4 1 1" ""; one C3 4 "2 1 2" ""
read -r DSTAR DN < <(python3 - $O <<'PY'
import json, sys
from pathlib import Path
O = Path(sys.argv[1]); dn = {"C0": "1 2 2", "C1": "1 1 4", "C2": "4 1 1", "C3": "2 1 2"}
t = {k: json.load(open(O / f"{k}-x16-np4/record/record.json"))["points"][0]["median_time_per_step_s"] for k in dn}
best = min(t, key=t.get)
if t[best] > 0.99 * t["C0"]: best = "C0"   # ties within 1 %: keep C0
print(best, dn[best])
PY
)
echo "D* = $DSTAR ($DN)"
echo "== B: settings on D* $(date -u +%FT%TZ)"
for id in C4 C5 C6 C7 C8; do one $id 4 "$DN" "${SET[$id]}"; done
C9=$(python3 - $O $DSTAR <<'PY'
import json, sys
from pathlib import Path
O, d = Path(sys.argv[1]), sys.argv[2]
t = lambda k: json.load(open(O / f"{k}-x16-np4/record/record.json"))["points"][0]["median_time_per_step_s"]
g = min(("C6", "C7"), key=t)
print(g if t(g) < 0.98 * t(d) else "")
PY
)
if [ -n "$C9" ]; then echo "C9 = D* + C4 + $C9"; one C9 4 "$DN" "${SET[C4]};${SET[$C9]}"; else echo "C9 not formed: neither C6 nor C7 beat D* by > 2 % (C9 = C4)"; fi
echo "== C: decomposition np 2 $(date -u +%FT%TZ)"
one C0 2 "1 2 1" ""; one C10 2 "1 1 2" ""; one C11 2 "2 1 1" ""
python3 - $O <<'PY' | tee $O/summary.txt
import json, re, statistics as st
from pathlib import Path
O = Path(__import__("sys").argv[1])
def info(d):
    r = json.load(open(d / "record/record.json")); p = r["points"][0]
    its = []
    for f in sorted((d / "runs").glob("*/stdout.txt")):
        t = f.read_text(); steps = len(re.findall(r"^Time = ", t, re.M))
        pit = sum(int(x) for x in re.findall(r"Solving for p, .*No Iterations (\d+)", t))
        its.append(pit / steps if steps else float("nan"))
    sets = sorted(set(re.findall(r"^# run_baseline: (set .*|decomposition .*)$", (sorted((d / "runs").glob("*/stdout.txt"))[0]).read_text(), re.M)))
    return p["median_time_per_step_s"], p["spread_pct"], st.median(its), p["median_run"].get("of_hygiene"), sets
rows = {}
for d in sorted(O.glob("C*-np*")):
    if (d / "record/record.json").exists(): rows[d.name] = info(d)
for np_ in (4, 2):
    for s in ("x16", "stock"):
        base = rows.get(f"C0-{s}-np{np_}")
        for k, (t, sp, it, h, sets) in sorted(rows.items()):
            if k.endswith(f"-{s}-np{np_}"):
                print(f"{k:16s} {t:.5f} s/step ({sp:.1f} %), vs C0 {t / base[0]:.4f}, p GAMG iterations/step {it:.1f}, hygiene {h}; {'; '.join(sets)}")
PY
echo "end $(date -u +%FT%TZ)"
