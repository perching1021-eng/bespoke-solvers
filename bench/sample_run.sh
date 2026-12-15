#!/usr/bin/env bash
# Run one timed repeat while a background sampler logs the machine state the run sees (perf_channel395.sh SAMPLE=1; A-059, v9 attempt 2).
# Every SAMPLE_S s (default 0.5) one line goes to OUT/samples.txt: UTC time, package C, the mean scaling_cur_freq MHz of the CPUs the
# PROC processes (default: channel395, ch395, pimpleFoam) last ran on (/proc/<pid>/stat field 39, so no binding is assumed), their
# summed AnonHugePages kB (/proc/<pid>/smaps_rollup), and the first one's [stack] start address (/proc/<pid>/maps; identical across
# repeats when ASLR is off) and its THP_enabled flag (/proc/<pid>/status; 0 under bench/nothp.py). The sampler is pinned to
# SAMPLE_CPU (default the last CPU), away from the ranks, and skips its own children. Exit code = the command's.
# Each line ends with 'cpus' and the CPUs the PROC processes were seen on, then 'others_on_own': the number of runnable threads of
# other users (uid 1000-59999, not ours) last seen on those CPUs (ps -eLo; A-068, orch's #205 review: /proc/stat cannot tell
# their time on our CPUs from ours). Package C is the hottest package (bench/thermal.sh).
# A summary line ends the file: samples, mean MHz, max package C, max AnonHugePages, the stack address, THP_enabled. A 'cotenant' line
# follows it: the busy CPUs during the run on the run's own CPUs, their hyperthread siblings, the rest of the run's packages and the
# other packages, from /proc/stat before and after the run (bench/cotenant.py; A-068, for shared nodes). A 'throttle' line ends the
# file: every package's package_throttle_count before and after the run and the rise, in package-id order (A-068: a per-repeat
# thermal check on nodes where a package throttles under other users' load).
# Usage: sample_run.sh OUT -- command args...
OUT=$1; shift; [ "${1:-}" = -- ] && shift
mkdir -p "$OUT"
SAMPLE_S=${SAMPLE_S:-0.5} PROC=${PROC:-channel395|ch395|pimpleFoam}
SAMPLE_CPU=${SAMPLE_CPU:-$(($(nproc --all) - 1))}
. "$(dirname "${BASH_SOURCE[0]}")/thermal.sh"
sampler() {
  local p c f s k t ahp stk thp oo me=$BASHPID uid
  uid=$(id -u)
  while :; do
    s=0 k=0 ahp=0 stk=na thp=na cl=
    for p in $(pgrep -u "$(id -u)" -x "$PROC" 2>/dev/null); do
      [ "$(awk '{print $4}' "/proc/$p/stat" 2>/dev/null)" = "$me" ] && continue   # the sampler's own sleep
      c=$(awk '{print $39}' "/proc/$p/stat" 2>/dev/null) && [ -n "$c" ] && cl="$cl,$c" &&
        f=$(cat "/sys/devices/system/cpu/cpu$c/cpufreq/scaling_cur_freq" 2>/dev/null) && { s=$((s + f / 1000)); k=$((k + 1)); }
      ahp=$((ahp + $(awk '/^AnonHugePages:/ {print $2}' "/proc/$p/smaps_rollup" 2>/dev/null || echo 0)))
      [ "$thp" = na ] && thp=$(awk '/^THP_enabled:/ {print $2}' "/proc/$p/status" 2>/dev/null) && [ -n "$thp" ] || thp=${thp:-na}
      if [ "$stk" = na ]; then stk=$(awk '/\[stack\]/ {split($1, a, "-"); print a[1]; exit}' "/proc/$p/maps" 2>/dev/null); [ -n "$stk" ] || stk=na; fi
    done
    t=$(thermal_pkg_c) || t=na
    oo=na
    [ -n "$cl" ] && oo=$(ps -eLo uid=,psr=,stat= 2>/dev/null |
      awk -v me="$uid" -v cl="$cl," '$1 >= 1000 && $1 < 60000 && $1 != me && $3 ~ /^R/ && index(cl, "," $2 ",") {n++} END {print n + 0}')
    echo "$(date -u +%T.%N | cut -c1-12) pkgC $t MHz $([ $k -gt 0 ] && echo $((s / k)) || echo na) procs $k AnonHugePages_kB $ahp stack $stk thp $thp cpus $([ -n "$cl" ] && echo "${cl#,}" || echo na) others_on_own $oo"
    sleep "$SAMPLE_S"
  done
}
export -f sampler thermal_pkg_c thermal_pkgs_c; export SAMPLE_S PROC
taskset -c "$SAMPLE_CPU" bash -c sampler > "$OUT/samples.txt" 2>&1 &
SP=$!
thr0=$(thermal_pkgs_throttle)
grep '^cpu[0-9]' /proc/stat > "$OUT/.stat0"
"$@"; rc=$?
grep '^cpu[0-9]' /proc/stat > "$OUT/.stat1"
thr1=$(thermal_pkgs_throttle)
kill "$SP" 2>/dev/null; wait "$SP" 2>/dev/null
awk '$5 != "na" {m += $5; n++} $3 != "na" && $3 + 0 > t {t = $3 + 0} $9 + 0 > a {a = $9 + 0} $11 != "na" && s == "" {s = $11} $13 != "na" && h == "" {h = $13}
     END {printf "summary: samples %d mean_MHz %.0f max_pkgC %d max_AnonHugePages_kB %d stack %s THP_enabled %s\n", n, (n ? m / n : 0), t, a, (s == "" ? "na" : s), (h == "" ? "na" : h)}' \
    "$OUT/samples.txt" >> "$OUT/samples.txt"
python3 "$(dirname "${BASH_SOURCE[0]}")/cotenant.py" "$OUT/.stat0" "$OUT/.stat1" "$OUT/samples.txt" "$SAMPLE_CPU" >> "$OUT/samples.txt" 2>&1
rm -f "$OUT/.stat0" "$OUT/.stat1"
echo "throttle: package_throttle_count before ${thr0:-na} after ${thr1:-na} rise $(paste -d' ' <(tr , '\n' <<< "${thr0:-na}") <(tr , '\n' <<< "${thr1:-na}") |
  awk '{print ($1 ~ /^[0-9]+$/ && $2 ~ /^[0-9]+$/) ? $2 - $1 : "na"}' | paste -sd, -) (per package, package-id order)" >> "$OUT/samples.txt"
exit $rc
