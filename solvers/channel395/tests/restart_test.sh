#!/usr/bin/env bash
# Bitwise restart check (A-001, T-016): on the same ranks, 20 steps in one run must give exactly the
# same restart.bin (u, v, w, p) as 10 steps, a restart, and 10 more steps. WALE is on (the default),
# so the eddy viscosity is covered too. Runs on 1 and 4 ranks; prints one line per rank count.
#   bash tests/restart_test.sh
# Env (set by ctest, same as run_tests.sh): BIN (folder with channel395), GRID, OUT_DIR, MPIRUN, MPIRUN_FLAGS
set -u
here=$(cd "$(dirname "$0")/.." && pwd)
cd "$here" || exit 1
out=${OUT_DIR:-build/out}/restart
G=${GRID:-case/grid.dat}
bin=${BIN:-./build}/channel395
fail=0
for n in 1 4; do
  d=$out/np$n
  rm -rf "$d"
  mkdir -p "$d/full" "$d/half" "$d/resumed"
  run() {  # run <outdir> <steps> [more options]: 300 s timeout so a deadlock fails instead of hanging
    local o=$1 s=$2; shift 2
    # shellcheck disable=SC2086
    timeout 300 ${MPIRUN:-mpirun} -n "$n" ${MPIRUN_FLAGS:---map-by :OVERSUBSCRIBE} "$bin" -grid "$G" \
      -steps "$s" -save "$s" -stats 1000 -log "$s" -out "$o" "$@" >"$o/stdout.txt" 2>&1
  }
  run "$d/full" 20 -init laminar && run "$d/half" 10 -init laminar &&
    run "$d/resumed" 10 -init "restart:$d/half/restart.bin"
  rc=$?
  if [ $rc -ne 0 ]; then
    printf 'FAIL  restart-%-4s ranks=%-2s (a run failed, rc=%s; see %s/*/stdout.txt)\n' "$n" "$n" "$rc" "$d"
    fail=1
  elif cmp -s "$d/full/restart.bin" "$d/resumed/restart.bin" &&
       [ "$(cat "$d/full/restart.txt")" = "$(cat "$d/resumed/restart.txt")" ]; then
    printf 'PASS  restart-%-4s ranks=%-2s (20 steps == 10 + restart + 10, bitwise; clock %s)\n' "$n" "$n" \
      "$(tr '\n' ' ' <"$d/full/restart.txt")"
  else
    printf 'FAIL  restart-%-4s ranks=%-2s (restart.bin or restart.txt differ: %s/full vs %s/resumed)\n' "$n" "$n" "$d" "$d"
    fail=1
  fi
done
exit $fail
