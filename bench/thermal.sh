# Thermal precondition and machine state for timing series. Sourced by bench/perf_channel395.sh; job scripts may source it too.
#
# Why (orch, 2026-12-13 11:44 UTC): scorecard v7's first build (scorecard-v7-a036-r0) failed the 5 % spread rule at one point while
# d1's package was throttling (97 C, P-cores 3.9 GHz, +6k throttle events); its one re-time with a package <= 50 C cool-down passed
# (a036-v7-retime-d1-lab-12900k). A cool-down before EVERY series of BOTH codes, with the state logged, makes future cards immune to
# this, symmetrically. The limit and the maximum wait are runtime settings (CLAUDE.md rule 10), not constants.
#
# Portable: every sensor is optional. A node without a package sensor logs "n/a" and does not wait (thermal_wait returns 2).
#   thermal_pkg_c          package temperature in whole degrees C: the x86_pkg_temp thermal zone, else hwmon coretemp "Package id 0",
#                          else hwmon k10temp Tctl; prints nothing and returns 1 if there is none
#   thermal_state TAG [N]  one line: tag, UTC time, 1-min load, governor, mean scaling_cur_freq of cpu0..cpu(N-1) in MHz (N default 8),
#                          package C, cpu0's package_throttle_count (a counter: compare the lines before and after a series)
#   thermal_wait C MAX     poll every 10 s until the package is <= C degrees, for at most MAX s: 0 when cool, 1 on timeout, 2 without a sensor

thermal_pkg_c() {
  local z t l
  for z in /sys/class/thermal/thermal_zone*; do
    if [ "$(cat "$z/type" 2>/dev/null)" = x86_pkg_temp ] && t=$(cat "$z/temp" 2>/dev/null) && [ -n "$t" ]; then
      echo $((t / 1000)); return 0
    fi
  done
  for z in /sys/class/hwmon/hwmon*; do
    case "$(cat "$z/name" 2>/dev/null)" in
      coretemp)
        for l in "$z"/temp*_label; do
          if [ "$(cat "$l" 2>/dev/null)" = "Package id 0" ] && t=$(cat "${l%_label}_input" 2>/dev/null) && [ -n "$t" ]; then
            echo $((t / 1000)); return 0
          fi
        done ;;
      k10temp)
        if t=$(cat "$z/temp1_input" 2>/dev/null) && [ -n "$t" ]; then echo $((t / 1000)); return 0; fi ;;
    esac
  done
  return 1
}

thermal_state() {
  local tag=$1 n=${2:-8} c f mhz=0 k=0 t thr
  for ((c = 0; c < n; c++)); do
    if f=$(cat "/sys/devices/system/cpu/cpu$c/cpufreq/scaling_cur_freq" 2>/dev/null) && [ -n "$f" ]; then
      mhz=$((mhz + f / 1000)); k=$((k + 1))
    fi
  done
  t=$(thermal_pkg_c) || t=n/a
  thr=$(cat /sys/devices/system/cpu/cpu0/thermal_throttle/package_throttle_count 2>/dev/null) || thr=n/a
  echo "state $tag $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)" \
       "governor $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null || echo n/a)" \
       "cpu0-$((n - 1))_MHz $([ "$k" -gt 0 ] && echo $((mhz / k)) || echo n/a) pkg_C $t pkg_throttle_count $thr"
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
