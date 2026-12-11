#!/usr/bin/env bash
# Build OpenFOAM from source, headless, in the background.
#
#   setsid nohup bash bench/build_openfoam.sh > ~/OpenFOAM/build.out 2>&1 < /dev/null &
#   cat ~/OpenFOAM/build.status          # progress: one line per event
#
# Waits for mains power first: a full build on battery can drain it mid-compile,
# and a sudden power-off can leave half-written object files. FORCE=1 skips the wait.
# Knobs: SRC (source tree), JOBS (parallel compiles; 8 keeps 16 GB RAM safe).
# Interrupted? Run it again: wmake only rebuilds what is missing.

SRC=${SRC:-$HOME/OpenFOAM/OpenFOAM-v2606}
JOBS=${JOBS:-8}
status=$HOME/OpenFOAM/build.status

say() { echo "[$(date '+%F %T')] $*" | tee -a "$status"; }
on_mains() {
    local s
    for s in /sys/class/power_supply/*; do
        [ "$(cat "$s/type" 2>/dev/null)" = Mains ] && [ "$(cat "$s/online" 2>/dev/null)" = 1 ] && return 0
    done
    return 1
}

if [ "${FORCE:-0}" != 1 ] && ! on_mains; then
    say "waiting for mains power (plug in the charger; FORCE=1 skips the wait)"
    until on_mains; do sleep 30; done
fi

cd "$SRC" || { say "no source tree at $SRC"; exit 1; }
# shellcheck disable=SC1091
source etc/bashrc || { say "sourcing etc/bashrc failed"; exit 1; }

say "build started: $SRC, $JOBS jobs, log $SRC/log.$WM_OPTIONS"
start=$(date +%s)
nice -n 10 ./Allwmake -j "$JOBS" -s -q -l
rc=$?
mins=$(( ($(date +%s) - start) / 60 ))

log="$SRC/log.$WM_OPTIONS"
nerr=$(grep -c -E ' error: |Error [0-9]+' "$log" 2>/dev/null)
say "build finished: exit code $rc, $mins min, ${nerr:-?} error lines in $log"

hash -r
for app in blockMesh renumberMesh checkMesh decomposePar reconstructPar pimpleFoam postChannel foamDictionary; do
    if command -v "$app" >/dev/null; then say "  ok   $app"; else say "  MISS $app"; fi
done
say "done"
