#!/usr/bin/env bash
# Pre-run burn before every timed repeat (perf_channel395.sh PRE_BURN=S, via run_scaling.py --pre-repeat; A-059, v9 attempt 2): load
# the run's own cores with the memory-bandwidth triad (ch395 --mode triad, same mpirun pinning as the run) for S seconds, then return,
# so every timed run starts from the same warm state (the labs cap package power at PL1 65 W over a 28 s window; S = 60 is about
# 2 x that window). Measured (Phase A, lab-4, stock np 4, record v9a2-phasea-power-lab-12900k-4): the triad is memory-bound and
# draws less than PL1, so it does NOT drain the turbo budget; runs stayed near 4.9 GHz, not at the power-limited ~4.6 GHz. What it
# gives is a reproducible start state (spread 1.67 % over 10 repeats). The same burn for both codes. Untimed; the output (one line plus the
# state after the burn) goes to the repeat's clocks.txt.
# Usage: PRE_BURN=60 BURN_BIN=<build>/ch395 PIN="--bind-to core --map-by core" bench/pre_burn.sh NP [NCORE]
cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 2
. bench/thermal.sh
np=${1:?usage: pre_burn.sh NP [NCORE]} n=${2:-8} S=${PRE_BURN:-60} BIN=${BURN_BIN:?set BURN_BIN to a ch395 binary} PIN=${PIN:---bind-to core --map-by core}
d=$(mktemp -d "${TMPDIR:-/tmp}/preburn.XXXXXX")
t0=$SECONDS
# shellcheck disable=SC2086
OMP_NUM_THREADS=1 timeout -s TERM "$S" mpirun -n "$np" $PIN "$BIN" --mode triad --set triad.repeats=100000000 --out "$d" > "$d/log" 2>&1
rc=$?
for _ in 1 2 3 4 5 6 7 8 9 10; do pgrep -u "$(id -u)" -f "$d" > /dev/null || break; sleep 0.5; done   # this burn's ranks only
echo "pre-burn: triad on $np ranks for $((SECONDS - t0)) s (timeout rc $rc; 124 = ran the full $S s)"
thermal_state repeat-start "$n"
rm -rf "$d"
[ "$rc" = 124 ] && exit 0 || exit 1
