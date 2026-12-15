# Thermal precondition and machine state for timing series. Sourced by bench/perf_channel395.sh; job scripts may source it too.
#
# Why (orch, 2026-12-13 11:44 UTC): scorecard v7's first build (scorecard-v7-a036-r0) failed the 5 % spread rule at one point while
# d1's package was throttling (97 C, P-cores 3.9 GHz, +6k throttle events); its one re-time with a package <= 50 C cool-down passed
# (a036-v7-retime-d1-lab-12900k). A cool-down before EVERY series of BOTH codes, with the state logged, makes future cards immune to
# this, symmetrically. The limit and the maximum wait are runtime settings (CLAUDE.md rule 10), not constants.
#
# Portable: every sensor is optional. A node without a package sensor logs "n/a" and does not wait (thermal_wait returns 2).
# A node with several packages (sockets) is covered whole: the hottest package and the sum of the throttle counters (A-068, host6).
# On a one-package node every value is the same as before.
#   thermal_pkgs_c         each package's temperature in whole degrees C, comma-separated in package-id order: hwmon coretemp
#                          "Package id N", else the x86_pkg_temp thermal zones, else hwmon k10temp Tctl; returns 1 if there is none
#   thermal_pkg_c          the hottest package's temperature (the maximum of thermal_pkgs_c); prints nothing and returns 1 without a sensor
#   thermal_pkgs_throttle  each package's package_throttle_count, comma-separated in package-id order (read on one CPU of each package)
#   thermal_state TAG [N]  one line: tag, UTC time, 1-min load, governor, mean scaling_cur_freq of cpu0..cpu(N-1) in MHz (N default 8),
#                          pkg_C (the hottest package), pkg_throttle_count (summed over packages: a counter, compare the lines before
#                          and after a series), then pkgs_C and pkgs_throttle_count per package
#   thermal_wait C MAX     poll every 10 s until every package is <= C degrees, for at most MAX s: 0 when cool, 1 on timeout, 2 without a sensor

thermal_pkgs_c() {
  local z l t out
  out=$(for z in /sys/class/hwmon/hwmon*; do
          [ "$(cat "$z/name" 2>/dev/null)" = coretemp ] || continue
          for l in "$z"/temp*_label; do
            case "$(cat "$l" 2>/dev/null)" in
              "Package id "*) t=$(cat "${l%_label}_input" 2>/dev/null) && [ -n "$t" ] && echo "$(awk '{print $3}' "$l") $((t / 1000))" ;;
            esac
          done
        done | sort -n | awk '{print $2}' | paste -sd, -)
  [ -n "$out" ] || out=$(for z in /sys/class/thermal/thermal_zone*; do
          [ "$(cat "$z/type" 2>/dev/null)" = x86_pkg_temp ] && t=$(cat "$z/temp" 2>/dev/null) && [ -n "$t" ] && echo $((t / 1000))
        done | paste -sd, -)
  [ -n "$out" ] || out=$(for z in /sys/class/hwmon/hwmon*; do
          [ "$(cat "$z/name" 2>/dev/null)" = k10temp ] && t=$(cat "$z/temp1_input" 2>/dev/null) && [ -n "$t" ] && { echo $((t / 1000)); break; }
        done)
  [ -n "$out" ] && echo "$out"
}

thermal_pkg_c() {
  local s
  s=$(thermal_pkgs_c) || return 1
  echo "$s" | tr , '\n' | sort -n | tail -1
}

thermal_pkgs_throttle() {
  local c
  for c in /sys/devices/system/cpu/cpu[0-9]*; do
    [ -r "$c/topology/physical_package_id" ] || continue
    echo "$(cat "$c/topology/physical_package_id") $(cat "$c/thermal_throttle/package_throttle_count" 2>/dev/null || echo n/a)"
  done | sort -n -k1,1 -u | awk '{print $2}' | paste -sd, -
}

thermal_state() {
  local tag=$1 n=${2:-8} c f mhz=0 k=0 t ts thr thrs
  for ((c = 0; c < n; c++)); do
    if f=$(cat "/sys/devices/system/cpu/cpu$c/cpufreq/scaling_cur_freq" 2>/dev/null) && [ -n "$f" ]; then
      mhz=$((mhz + f / 1000)); k=$((k + 1))
    fi
  done
  t=$(thermal_pkg_c) || t=n/a
  ts=$(thermal_pkgs_c) || ts=n/a
  thrs=$(thermal_pkgs_throttle); [ -n "$thrs" ] || thrs=n/a
  thr=$(echo "$thrs" | awk -F, '{for (i = 1; i <= NF; i++) {if ($i !~ /^[0-9]+$/) {print "n/a"; exit} s += $i} print s}')
  echo "state $tag $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)" \
       "governor $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null || echo n/a)" \
       "cpu0-$((n - 1))_MHz $([ "$k" -gt 0 ] && echo $((mhz / k)) || echo n/a) pkg_C $t pkg_throttle_count $thr" \
       "pkgs_C $ts pkgs_throttle_count $thrs"
}

thermal_wait() {
  local lim=$1 max=$2 t0=$SECONDS t
  t=$(thermal_pkg_c) || return 2
  while [ "$t" -gt "$lim" ]; do
    [ $((SECONDS - t0)) -ge "$max" ] && return 1
    sleep 10
    t=$(thermal_pkg_c) || return 2
  done
  return 0
}
