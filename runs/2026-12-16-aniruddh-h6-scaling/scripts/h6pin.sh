# A-068 host6 rank placement (sourced by the check and scaling jobs; addendum 2).
# h6pin TAG OUTDIR: sets and exports PIN for the next harness call, or returns 1 (the caller stops).
# - The other user's service: the THREAD with the most cumulative CPU time among other users' busy threads (ps -eLo). Its affinity is
#   all of package 1, and it moves (core 14 until 09:01 UTC 15 Dec, then 16), so placement is decided again before every call.
# - Cores, in rank order: package 1's 9 other cores ascending, the first 8 of them; then package 0's cores 0-7; then package 1's 9th;
#   then core 8. So np 1-8 sit on package 1, 16 = 8+8, 18 = 9+9, and core 9 is never a rank's (the job's own processes live on
#   core 9: taskset 9,29; the sampler on 29).
# - Each rank is bound to the FIRST hardware thread of its core: pe-list entries with :hwtcpus are hwloc logical PU indices, and
#   logical 2c = cpu c on this node (checked 15 Dec). The siblings stay empty, so the cotenant 'siblings' figure is other users and
#   the kernel only (with core binding our own ranks hopped between both threads, which read as sibling load).
# - A probe launches 18 ranks with PIN and checks each one's affinity is exactly its intended cpu; the result goes to
#   OUTDIR/pin-TAG.txt. Any mismatch returns 1.
h6pin() {
  local tag=$1 out=$2 me b bc c P1=() cores want got
  me=$(id -u)
  b=$(ps -eLo uid=,psr=,pcpu=,time= --sort=-time | awk -v me="$me" '$1 != me && $3 > 50 {print $2; exit}')
  [ -n "$b" ] || { echo "h6pin $tag: no busy service thread found: stop"; return 1; }
  bc=$(cut -d, -f1 < /sys/devices/system/cpu/cpu$b/topology/thread_siblings_list | cut -d- -f1)
  [ "$(cat /sys/devices/system/cpu/cpu$bc/topology/physical_package_id)" = 1 ] || { echo "h6pin $tag: service on core $bc, not on package 1: stop"; return 1; }
  for c in 10 11 12 13 14 15 16 17 18 19; do [ "$c" = "$bc" ] || P1+=("$c"); done
  cores="${P1[*]:0:8} 0 1 2 3 4 5 6 7 ${P1[8]} 8"
  PIN="--map-by pe-list=$(for c in $cores; do echo $((2 * c)); done | paste -sd,):ordered:hwtcpus"
  export PIN
  want=$(echo $cores | tr ' ' '\n' | awk '{print NR - 1, $1}')
  got=$(mpirun -n 18 $PIN bash -c 'echo $OMPI_COMM_WORLD_RANK $(taskset -pc $$ | sed "s/.*: //")' 2>&1 | sort -n)
  { echo "# h6pin $tag $(date -u +%FT%TZ): service thread on cpu $b (core $bc); rank -> intended cpu; then each rank's affinity from a probe"
    echo "PIN $PIN"; echo "$want" | sed 's/^/want /'; echo "$got" | sed 's/^/got  /'; } > "$out/pin-$tag.txt"
  if [ "$want" != "$got" ]; then echo "h6pin $tag: probe affinity differs from the plan (see $out/pin-$tag.txt): stop"; return 1; fi
  echo "h6pin $tag: service on core $bc; PIN $PIN (probe ok)"
}
