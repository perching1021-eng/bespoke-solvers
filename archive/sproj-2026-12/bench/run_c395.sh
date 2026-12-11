#!/usr/bin/env bash
# Scaling series for channel395 (our solver), the counterpart of run_strong.sh.
#
# Usage:  bash bench/run_c395.sh FACTOR "RANKS" [STEPS]
#   FACTOR  mesh refinement per direction, rounded exactly as setup_case.sh rounds
#           blockMesh's counts: per block round(40 f) x round(25 f) x round(30 f), two
#           blocks in y, so both codes run the same mesh. dt = 0.2 / f (same CFL).
#   RANKS   rank counts, e.g. "1 2 4"
#   STEPS   steps per run [200]
# Env:    REPEATS=2  CORES=p|all (as run_strong.sh: p = P-cores only)  COOLDOWN=10
#         RESULTS_DIR=...  TAG=strong|weak (folder name only)
# The cost per step of channel395 does not depend on the flow (direct pressure
# solve, no iterations), so the runs start from the laminar profile + noise.
# Output: results/c395-<TAG>-f<FACTOR>-<stamp>/log.n<N>.r<rep>, summary.md
set -euo pipefail
FACTOR=${1:?usage: run_c395.sh FACTOR "RANKS" [STEPS]}
ranks=${2:?rank list}
STEPS=${3:-200}
here=$(cd "$(dirname "$0")/.." && pwd)
exe=$here/channel395/build/channel395
[ -x "$exe" ] || { echo "build channel395 first (make -C channel395)"; exit 1; }

read -r nx ny nz dt <<<"$(python3 -c "
f=$FACTOR
r=lambda n: max(1, round(n*f))
print(r(40), 2*r(25), r(30), f'{0.2/f:.6g}')")"

# Cores: same rules as run_strong.sh.
core_mhz=$(lscpu -p=CORE,MAXMHZ | grep -v '^#' | sort -t, -k1,1n -u)
top=$(cut -d, -f2 <<<"$core_mhz" | sort -g | tail -1)
nspeeds=$(cut -d, -f2 <<<"$core_mhz" | sort -u | wc -l)
if [ "$nspeeds" -gt 1 ]; then CORES=${CORES:-p}; else CORES=${CORES:-all}; fi
case $CORES in
  p)   use=$(awk -F, -v t="$top" '$2==t {print $1}' <<<"$core_mhz" | paste -sd,) ;;
  all) use=$(cut -d, -f1 <<<"$core_mhz" | paste -sd,) ;;
  *)   echo "CORES must be p or all"; exit 1 ;;
esac
nuse=$(tr , '\n' <<<"$use" | wc -l)
for n in $ranks; do
  [ "$n" -le "$nuse" ] || { echo "n=$n > $nuse usable cores (CORES=$CORES: $use)"; exit 1; }
done
if [ "$CORES" = p ]; then map=(--map-by "pe-list=$use:ordered"); else map=(--map-by core); fi
REPEATS=${REPEATS:-2}; COOLDOWN=${COOLDOWN:-10}

out=${RESULTS_DIR:-$here/results}/c395-${TAG:-strong}-f${FACTOR}-$(date +%Y%m%d-%H%M%S)
mkdir -p "$out"
grid=$out/grid.dat
python3 "$here/channel395/tools/make_grid.py" --nx "$nx" --ny "$ny" --nz "$nz" -o "$grid" >/dev/null
echo "factor=$FACTOR mesh=${nx}x${ny}x${nz} cells=$((nx*ny*nz)) dt=$dt steps=$STEPS ranks=[$ranks] repeats=$REPEATS cores=$CORES($use)" | tee "$out/run.info"

for rep in $(seq 1 "$REPEATS"); do
  for n in $ranks; do
    log=$out/log.n${n}.r${rep}
    echo ">> n=$n rep=$rep  ($(date +%H:%M:%S))"
    mpirun -np "$n" "${map[@]}" --bind-to core \
      "$exe" -grid "$grid" -dt "$dt" -steps "$STEPS" -les 1 -init laminar -stats "$STEPS" \
      -log "$STEPS" -save "$((STEPS + 1))" -out "$out/run.n${n}" > "$log" 2>&1 || echo "   FAILED (see $log)"
    rm -rf "$out/run.n${n}"/restart.*
    sleep "$COOLDOWN"
  done
done

# Summary: best and mean of the repeats, speedup and efficiency against 1 rank.
python3 - "$out" <<'PY'
import glob, os, re, sys, statistics as st
out = sys.argv[1]
info = open(os.path.join(out, "run.info")).read().strip()
cells = int(re.search(r"cells=(\d+)", info).group(1))
rows = {}
for p in glob.glob(os.path.join(out, "log.n*.r*")):
    n = int(re.search(r"log\.n(\d+)\.r", p).group(1))
    t = re.search(r"time per step: ([0-9.]+) ms\s+\(rhs ([0-9.]+), pressure solve ([0-9.]+), halos ([0-9.]+), "
                  r"nu_t ([0-9.]+), update ([0-9.]+)", open(p).read())
    if t:
        rows.setdefault(n, []).append([float(x) for x in t.groups()])
md = [f"# channel395 {os.path.basename(out)}", "", info, "",
      "Time per step in ms (max over ranks), best of the repeats; parts from the best run.", "",
      "| ranks | ms/step | mean of repeats | speedup | efficiency | ns per cell-step | rhs | pressure | halos | nu_t | update |",
      "|---|---|---|---|---|---|---|---|---|---|---|"]
t1 = min(r[0] for r in rows[1]) if 1 in rows else None
for n in sorted(rows):
    best = min(rows[n], key=lambda r: r[0])
    mean = st.mean(r[0] for r in rows[n])
    sp = f"{t1 / best[0]:.2f}" if t1 else "–"
    ef = f"{t1 / best[0] / n:.2f}" if t1 else "–"
    md.append(f"| {n} | {best[0]:.2f} | {mean:.2f} | {sp} | {ef} | {best[0] * 1e6 / cells:.0f} | "
              + " | ".join(f"{x:.2f}" for x in best[1:]) + " |")
open(os.path.join(out, "summary.md"), "w").write("\n".join(md) + "\n")
print("\n".join(md))
PY
echo "done -> $out"
