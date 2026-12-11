#!/usr/bin/env bash
# Post-install checks, headless. Waits until bench/build_openfoam.sh reports "done",
# then runs: env_check, mpicount coverage, sysinfo, and the bandwidth (triad) series.
# Bandwidth needs a quiet machine on mains power: the script waits (up to 15 min)
# for the 1-min load average to drop below 1.5 and records the power state anyway.
#
#   bash bench/after_build.sh            # output: results/post-install-<date>/, summary.txt
set -u
here=$(cd "$(dirname "$0")/.." && pwd)
status=$HOME/OpenFOAM/build.status

until grep -q '\] done$' "$status" 2>/dev/null; do sleep 60; done

out=$here/results/post-install-$(date +%F-%H%M)
mkdir -p "$out"
sum=$out/summary.txt
echo "post-install checks, $(date '+%F %T')" >"$sum"
grep -E 'build finished|MISS' "$status" >>"$sum"

bash "$here/bench/env_check.sh" >"$out/env_check.txt" 2>&1
echo "env_check: $(grep -c 'MISS' "$out/env_check.txt") MISS lines (env_check.txt)" >>"$sum"
grep 'MISS' "$out/env_check.txt" >>"$sum"

bash "$here/bench/mpicount/coverage.sh" >"$out/coverage.txt" 2>&1
echo "coverage: exit $?, see coverage.txt" >>"$sum"

# ---- bandwidth: wait for a quiet machine
for _ in $(seq 15); do
  load=$(cut -d' ' -f1 /proc/loadavg)
  awk -v l="$load" 'BEGIN{exit !(l < 1.5)}' && break
  sleep 60
done
mains=0
for s in /sys/class/power_supply/*; do
  [ "$(cat "$s/type" 2>/dev/null)" = Mains ] && [ "$(cat "$s/online" 2>/dev/null)" = 1 ] && mains=1
done
bash "$here/bench/sysinfo.sh" >"$out/sysinfo.txt" 2>&1
echo "bandwidth conditions: mains=$mains, load average $(cut -d' ' -f1-3 /proc/loadavg)" >>"$sum"

export OMP_PLACES=cores OMP_PROC_BIND=close
bw() {  # label, then env assignments; best of 3 runs (each run is itself best of its repeats)
  local label=$1; shift
  for rep in 1 2 3; do env "$@" "$here/bench/bw_triad"; done >"$out/bw.$label.txt" 2>&1
  best=$(grep -oE 'triad bandwidth: [0-9.]+' "$out/bw.$label.txt" | awk '{print $3}' | sort -g | tail -1)
  bestwa=$(grep -oE '[0-9.]+ GB/s \(incl' "$out/bw.$label.txt" | awk '{print $1}' | sort -g | tail -1)
  echo "bandwidth $label: $best GB/s (3 streams), $bestwa GB/s (incl. write-allocate)" >>"$sum"
}
bw 1P   OMP_NUM_THREADS=1
bw 4P   OMP_NUM_THREADS=4
bw 8PE  OMP_NUM_THREADS=8
bw 1E   OMP_NUM_THREADS=1 OMP_PLACES='{8}'
echo "done $(date '+%T')" >>"$sum"
cat "$sum"
