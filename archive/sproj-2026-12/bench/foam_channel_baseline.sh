#!/usr/bin/env bash
# pimpleFoam baseline for channel395 (acceptance criterion A16): the tutorial
# periodicPlaneChannel, unchanged except for the run length and the averaging
# window, which match channel395's first run (results/channel395-m4-r1):
#   t = 0 .. 4000 (20 000 steps of 0.2), averages over t = 1000 .. 4000,
#   4 ranks with the tutorial's own decomposition (simple, 1 2 2), same 0.orig/U.
#
# Usage:  bash bench/foam_channel_baseline.sh           (waits for the build, then runs)
# Env:    WAIT=0       start now (pimpleFoam must exist)
#         END=4000 AVG_START=1000 NP=4
# It waits for the OpenFOAM build (build.status "done") and for after_build.sh to
# finish (the "done" line of its summary), so its bandwidth test runs on a quiet machine.
#
# Output: results/foam-baseline-<date>/
#   summary.txt          time per step, u_tau from the mean pressure gradient, run facts
#   graphs/              postChannel's folded profiles (Uf.xy, u.xy, v.xy, w.xy, uv.xy, ...)
#   log.*.tail           last lines of each log
#   and, if the channel395 result exists, its summary.md and uplus.png redone with
#   pimpleFoam added (in results/channel395-m4-r1/).
set -uo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
END=${END:-4000}
AVG_START=${AVG_START:-1000}
NP=${NP:-4}
WAIT=${WAIT:-1}
status=$HOME/OpenFOAM/build.status
log() { echo "[$(date '+%F %T')] $*"; }

if [ "$WAIT" = 1 ]; then
  log "waiting for the OpenFOAM build to finish"
  until grep -q '\] done' "$status" 2>/dev/null; do sleep 60; done
  log "build done; waiting (up to 60 min) for after_build.sh to finish"
  # after_build.sh writes summary.txt at its start and its last line, "done <time>",
  # at its end: wait for that line, so the bandwidth test has the machine to itself.
  for _ in $(seq 1 60); do
    grep -qs '^done ' "$here"/results/post-install-*/summary.txt && break
    sleep 60
  done
fi

. "$here/bench/foam_env.sh"
for app in blockMesh renumberMesh decomposePar pimpleFoam reconstructPar postChannel foamDictionary; do
  command -v $app >/dev/null || { log "ERROR: $app not found (build incomplete?)"; exit 1; }
done
tut=$FOAM_TUTORIALS/incompressible/pimpleFoam/LES/periodicPlaneChannel
[ -d "$tut" ] || { log "ERROR: no tutorial at $tut"; exit 1; }
out=$here/results/foam-baseline-$(date +%F)
case=$here/cases/foam-baseline
rm -rf "$case"
mkdir -p "$here/cases" "$out"
cp -r "$tut" "$case"
cd "$case" || exit 1
cp -r 0.orig 0

foamDictionary -entry endTime -set "$END" system/controlDict >/dev/null
foamDictionary -entry writeInterval -set 5000 system/controlDict >/dev/null
foamDictionary -entry functions/fieldAverage1/timeStart -set "$AVG_START" system/controlDict >/dev/null
if [ "$NP" != 4 ]; then
  foamDictionary -entry numberOfSubdomains -set "$NP" system/decomposeParDict >/dev/null
  foamDictionary -entry method -set scotch system/decomposeParDict >/dev/null
fi

run() {  # run <name> <command...>: log to log.<name>, stop on failure
  local name=$1; shift
  log "running $name"
  "$@" > "log.$name" 2>&1 || { log "ERROR: $name failed, see $case/log.$name"; tail -20 "log.$name"; exit 1; }
}
run blockMesh blockMesh
run renumberMesh renumberMesh -overwrite -constant
run decomposePar decomposePar
t0=$(date +%s)
run pimpleFoam mpirun -n "$NP" pimpleFoam -parallel
t1=$(date +%s)
run reconstructPar reconstructPar -latestTime
run postChannel postChannel -latestTime

# Facts from the solver log.
#  - time per step: ExecutionTime between step 100 and the last step (startup excluded)
#  - u_tau: the last "pressure gradient = G" of each step, averaged over t > AVG_START; u_tau = sqrt(G h), h = 1
awk -v t0="$AVG_START" '
  /^Time = / { t = $3; nstep++; if (g != "") { if (tp > t0) { s += g; n++ } } g = ""; tp = t }
  /pressure gradient = / { g = $NF }
  /^ExecutionTime = / { e = $3; if (nstep == 100) e100 = e; elast = e; slast = nstep }
  END {
    if (g != "" && tp > t0) { s += g; n++ }
    printf "steps %d\n", nstep
    printf "time_per_step_s %.6f   (ExecutionTime, steps 100..%d)\n", (elast - e100) / (slast - 100), slast
    printf "mean_pressure_gradient %.8e   (%d steps with t > %s)\n", s / n, n, t0
    printf "utau %.8e\n", sqrt(s / n)
  }' log.pimpleFoam > "$out/summary.txt"
{
  echo "case: $case (tutorial $tut, endTime $END, averages from $AVG_START, $NP ranks)"
  echo "wall time of the pimpleFoam run: $((t1 - t0)) s"
  grep -m1 "^Build" log.pimpleFoam
  grep -i "renumber" log.renumberMesh | grep -i "U\b\|field" | head -3
} >> "$out/summary.txt"
latest=$(ls -d graphs/*/ 2>/dev/null | sort -V | tail -1)
[ -n "$latest" ] && cp -r "$latest" "$out/graphs"
for f in log.*; do tail -30 "$f" > "$out/$f.tail"; done
cat "$out/summary.txt"

# Redo the channel395 comparison with pimpleFoam added.
r=$here/results/channel395-m4-r1
if [ -f "$r/profiles.dat" ] && [ -f "$out/graphs/Uf.xy" ]; then
  ut=$(awk '/^utau/ {print $2}' "$out/summary.txt")
  python3 "$here/channel395/tools/profiles.py" "$r" --foam "$out/graphs" --foam-utau "$ut" > "$out/comparison.txt" 2>&1
  log "comparison: $r/summary.md"
fi
log "done"
