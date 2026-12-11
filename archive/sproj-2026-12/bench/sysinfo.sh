#!/usr/bin/env bash
# Record the machine state next to every benchmark (results are meaningless without it).
# Usage: bash bench/sysinfo.sh [outfile]   (default: results/sysinfo-<date>.txt)
set -u
here=$(cd "$(dirname "$0")/.." && pwd)
. "$here/bench/foam_env.sh" 2>/dev/null   # so the OpenFOAM section is filled in when run from zsh
out=${1:-$here/results/sysinfo-$(date +%Y%m%d-%H%M%S).txt}
mkdir -p "$(dirname "$out")"
{
  echo "# date: $(date -Is)"
  echo "# host: $(uname -n)   kernel: $(uname -r)"
  echo; echo "## lscpu"; lscpu 2>/dev/null
  echo; echo "## per-core (look for different MAXMHZ = hybrid P/E cores)"; lscpu -e=CPU,CORE,SOCKET,NODE,MAXMHZ,MINMHZ 2>/dev/null
  echo; echo "## memory"; free -g 2>/dev/null
  echo; echo "## cpufreq governor / power profile"
  cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null
  command -v powerprofilesctl >/dev/null 2>&1 && { powerprofilesctl get 2>/dev/null || echo "power-profiles-daemon not running"; }
  for ps in /sys/class/power_supply/*; do   # mains adapter is AC, ADP1, ACAD... depending on the laptop
    [ "$(cat "$ps/type" 2>/dev/null)" = Mains ] && echo "mains $(basename "$ps") online: $(cat "$ps/online" 2>/dev/null)"
  done
  echo; echo "## load (benchmarks want an idle machine)"; uptime
  ps -eo pcpu,comm --sort=-pcpu 2>/dev/null | head -6
  echo; echo "## OpenFOAM"; env | grep -E '^(WM_|FOAM_API|FOAM_MPI)' | sort
  echo; echo "## MPI"; mpirun --version 2>&1 | head -2
  echo; echo "## compiler"; gcc --version 2>&1 | head -1
  if command -v likwid-topology >/dev/null 2>&1; then echo; echo "## likwid-topology"; likwid-topology -g 2>/dev/null; fi
} > "$out"
echo "wrote $out"
