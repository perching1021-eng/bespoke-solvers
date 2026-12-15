#!/usr/bin/env bash
# Usage: h6map.sh LAYOUT NP OUT PROGRAM [ARGS...]   -> mpirun -n NP --map-by pe-list=<cores>:ordered PROGRAM ARGS --out OUT
# One rank per physical core (OS cpu id of the core's first hyperthread); the core another user's busy service runs on, and its
# hyperthread pair, are never used. LAYOUT: s0 = the first NP cores of package 0; s1 = the first NP free cores of package 1;
# bal = NP/2 on each package. Writes OUT/bindings.txt (layout, cores, busy core) before starting.
set -euo pipefail
L=$1 NP=$2 OUT=$3; shift 3
me=$(id -u)
# the other user's long-running service: the THREAD with the most cumulative CPU time among other users' busy threads (ps -eLo; per-process ps gave the main thread's CPU, which wanders between cores 13 and 14 while the busy thread stays on 14: fixed 15 Dec 08:58 UTC) (sorting by %CPU alone
# picks short unbound bursts, which float over all cores)
busy=$(ps -eLo uid=,psr=,pcpu=,time= --sort=-time | awk -v me="$me" '$1 != me && $3 > 50 {print $2; exit}')
bcore=""; [ -n "$busy" ] && bcore=$(cut -d, -f1 < /sys/devices/system/cpu/cpu$busy/topology/thread_siblings_list | cut -d- -f1)
cores() {  # cores PKG: first hyperthread of each physical core on package PKG, skipping the busy core
  for c in /sys/devices/system/cpu/cpu[0-9]*; do
    n=${c##*cpu}; [ "$(cat $c/topology/physical_package_id)" = "$1" ] || continue
    [ "$(cut -d, -f1 < $c/topology/thread_siblings_list | cut -d- -f1)" = "$n" ] || continue
    [ "$n" = "$bcore" ] && continue; echo $n
  done | sort -n
}
mapfile -t P0 < <(cores 0); mapfile -t P1 < <(cores 1)
case $L in
  s0)  sel=("${P0[@]:0:$NP}") ;;
  s1)  sel=("${P1[@]:0:$NP}") ;;
  bal) h=$((NP / 2)); sel=("${P0[@]:0:$h}" "${P1[@]:0:$((NP - h))}") ;;
  *)   echo "h6map: unknown layout $L" >&2; exit 2 ;;
esac
[ "${#sel[@]}" = "$NP" ] || { echo "h6map: layout $L has only ${#sel[@]} free cores for np $NP" >&2; exit 2; }
list=$(IFS=,; echo "${sel[*]}")
mkdir -p "$OUT"
{ echo "layout $L np $NP"; echo "mpirun --map-by pe-list=$list:ordered (one rank per physical core, bound to the core)"
  echo "other user's busy core: ${bcore:-none} (thread pair $( [ -n "$bcore" ] && cat /sys/devices/system/cpu/cpu$bcore/topology/thread_siblings_list)), not used"
  for c in "${sel[@]}"; do echo "rank -> cpu $c package $(cat /sys/devices/system/cpu/cpu$c/topology/physical_package_id) numa $(basename /sys/devices/system/cpu/cpu$c/node* | tr -d node)"; done
} > "$OUT/bindings.txt"
exec mpirun -n "$NP" --map-by pe-list=$list:ordered "$@" --out "$OUT"
