#!/usr/bin/env bash
# Per-repeat precondition for timing series: perf_channel395.sh COOL_EACH=1 calls it through run_scaling.py --pre-repeat before EVERY
# timed repeat of both codes. Wait until the CPU package is <= COOL_C degrees C (bench/thermal.sh) and the 1-min load is < LOAD_MAX,
# then print one line about the waits and the repeat's start state (bench/thermal.sh thermal_state). Untimed; run_scaling.py writes
# the output to the repeat's run folder as clocks.txt.
#
# Why (Aniruddh via orch, 2026-12-14 06:16 UTC, v9 attempt 2): in back-to-back repeats the later runs of a point were slower as the
# package warmed (job 492: 38 -> 56 C over five np-4 runs), and the labs cap package power at PL1 65 W over a 28 s window, which a
# series of 10-20 s runs drains. A cool-down only before a series does not hold either state across its repeats. The load wait
# (default < 1.0) also gives the power budget time to recover. All limits are runtime settings (CLAUDE.md rule 10).
#
# Usage: COOL_C=50 COOL_WAIT=600 LOAD_MAX=1.0 LOAD_WAIT=600 bench/cool_repeat.sh [NCORE]   (NCORE: cores whose MHz thermal_state averages)
# COOL_C 0 turns the thermal wait off (the load wait stays). Exit: 0 both waits met (or the thermal wait off); 1 a wait timed out
# (the repeat runs anyway, and the line says TIMEOUT); 2 no package sensor (no thermal wait).
cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 2
. bench/thermal.sh
n=${1:-8} rc=0 lrc=0 t0=$SECONDS
if [ "${COOL_C:-50}" = 0 ]; then rc=3; else thermal_wait "${COOL_C:-50}" "${COOL_WAIT:-600}" || rc=$?; fi
tc=$((SECONDS - t0)) t1=$SECONDS
until awk -v m="${LOAD_MAX:-1.0}" '{ exit !($1 < m) }' /proc/loadavg; do
  if [ $((SECONDS - t1)) -ge "${LOAD_WAIT:-600}" ]; then lrc=1; break; fi
  sleep 5
done
case $rc in 0) c="package <= ${COOL_C:-50} C after $tc s" ;; 1) c="package > ${COOL_C:-50} C: TIMEOUT after $tc s" ;; 3) c="thermal wait off (COOL_C 0)" ;; *) c="no package sensor, no wait" ;; esac
[ $lrc = 0 ] && l="load < ${LOAD_MAX:-1.0} after $((SECONDS - t1)) s" || l="load >= ${LOAD_MAX:-1.0}: TIMEOUT after $((SECONDS - t1)) s"
echo "cool-repeat: $c; $l"
thermal_state repeat-start "$n"
{ [ $rc = 0 ] || [ $rc = 3 ]; } && [ $lrc = 0 ] && exit 0
[ $rc = 2 ] && exit 2
exit 1
