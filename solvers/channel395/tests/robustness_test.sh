#!/usr/bin/env bash
# Robustness batch (A-056, external review): bad input must stop every rank with a message, never hang or crash silently, and a
# checkpoint must describe itself and be checked on read. Prints one line per case.
#  1. poisson.mg_agg_group 0 and 2.5 are refused at start-up with the key in the message (2 ranks, run.dims=auto: the process-grid
#     model used it before the multigrid did, and a group of 0 divided by zero).
#  2. An output directory that cannot be created (under a regular file) stops all ranks with the message (rank 0 creates it).
#  3. Checkpoints: restart.txt carries the header (format, mesh, grid, decomp, precision, commit, checksum, bytes); no .tmp is left;
#     a restart written on 4 ranks is accepted on 1 (the checksum does not depend on the layout); a changed mesh line and a changed
#     checksum are refused with the reason; a one-line restart.txt (before A-056) is read with a warning; a missing restart.txt and
#     one whose line 1 is garbage are refused (A-061).
#  (4, the Decomp communicator, is tests/test_m1.cpp's "Decomp frees its communicator" check; 5, mpicount, is bench/mpicount's own
#   test.)
#   bash tests/robustness_test.sh
# Env (set by ctest, as for run_tests.sh): BIN (folder with channel395), GRID, OUT_DIR, MPIRUN, MPIRUN_FLAGS
set -u
here=$(cd "$(dirname "$0")/.." && pwd)
cd "$here" || exit 1
out=${OUT_DIR:-build/out}/robustness
G=${GRID:-case/grid.dat}
bin=${BIN:-./build}/channel395
rm -rf "$out"; mkdir -p "$out"
fail=0
logf() { echo "$out/logs/$(basename "$1").log"; }   # a run's stdout+stderr, outside its -out (which may not be creatable)
mkdir -p "$out/logs"
run() {  # run <np> <outdir> [options]: 120 s timeout, so a hang fails instead of blocking
  local n=$1 o=$2; shift 2
  # shellcheck disable=SC2086
  timeout 120 ${MPIRUN:-mpirun} -n "$n" ${MPIRUN_FLAGS:---map-by :OVERSUBSCRIBE} "$bin" -grid "$G" -out "$o" "$@" >"$(logf "$o")" 2>&1
}
expect_fail() {  # expect_fail <name> <regex> <np> <outdir> [options]: the run must stop (rc != 0, not the timeout's 124) with regex
  local name=$1 re=$2; shift 2
  local l; l=$(logf "$2")
  run "$@"; local rc=$?
  if [ $rc -eq 124 ]; then printf 'FAIL  %-34s (hung: killed by the 120 s timeout; %s)\n' "$name" "$l"; fail=1
  elif [ $rc -eq 0 ]; then printf 'FAIL  %-34s (the run succeeded; %s)\n' "$name" "$l"; fail=1
  elif ! grep -Eq "$re" "$l"; then printf 'FAIL  %-34s (rc %s, but no /%s/ in %s)\n' "$name" "$rc" "$re" "$l"; fail=1
  else printf 'PASS  %-34s (rc %s: %s)\n' "$name" "$rc" "$(grep -Eo "$re.{0,60}" "$l" | head -n 1)"; fi
}
mg=(--set poisson.solver=mg --set run.dims=auto -steps 2 -log 1 -save 2 -init laminar)

# 1. mg_agg_group
expect_fail "agg-group-0" "poisson.mg_agg_group: expected an integer >= 2" 2 "$out/agg0" "${mg[@]}" --set poisson.mg_agg_group=0
expect_fail "agg-group-2.5" "poisson.mg_agg_group: cannot parse" 2 "$out/agg25" "${mg[@]}" --set poisson.mg_agg_group=2.5

# 2. output directory that cannot be created (a directory under a regular file)
: > "$out/afile"
expect_fail "out-dir-uncreatable" "cannot create the output directory" 2 "$out/afile/sub" -steps 2 -init laminar

# 3. checkpoints
w=$out/w4; mkdir -p "$w"
if ! run 4 "$w" "${mg[@]}" -steps 6 -save 6; then
  printf 'FAIL  %-34s (the 4-rank run failed; %s)\n' "ckpt-write" "$(logf "$w")"; fail=1
else
  hdr=$(sed -n '2,$p' "$w/restart.txt" | awk '{print $1}' | paste -sd' ' -)
  want="format fields mesh grid decomp precision commit checksum bytes"
  tmps=$(find "$w" -name '*.tmp' | wc -l)
  bytes=$(stat -c %s "$w/restart.bin")
  if [ "$hdr" != "$want" ]; then printf 'FAIL  %-34s (header keys [%s], want [%s])\n' "ckpt-header" "$hdr" "$want"; fail=1
  elif [ "$tmps" -ne 0 ]; then printf 'FAIL  %-34s (%s .tmp file(s) left in %s)\n' "ckpt-header" "$tmps" "$w"; fail=1
  elif [ "$(awk '$1=="bytes"{print $2}' "$w/restart.txt")" != "$bytes" ]; then
    printf 'FAIL  %-34s (bytes line != restart.bin size %s)\n' "ckpt-header" "$bytes"; fail=1
  else printf 'PASS  %-34s (%s; no .tmp left; restart.bin %s bytes)\n' "ckpt-header" "$want" "$bytes"; fi
  r1=$out/r1; mkdir -p "$r1"
  if run 1 "$r1" "${mg[@]}" -steps 2 -init "restart:$w/restart.bin" && grep -q "header checked" "$(logf "$r1")"; then
    printf 'PASS  %-34s (written on 4 ranks, read on 1: checksum and mesh accepted)\n' "ckpt-cross-layout"
  else printf 'FAIL  %-34s (see %s)\n' "ckpt-cross-layout" "$(logf "$r1")"; fail=1; fi
  for c in mesh checksum legacy missing garbled; do
    k=$out/k-$c; mkdir -p "$k"; cp "$w/restart.bin" "$w/restart.txt" "$k/"
    case $c in
      mesh) awk '$1=="mesh"{$5=$5*2} {print}' "$w/restart.txt" > "$k/restart.txt" ;;
      checksum) awk '$1=="checksum"{$2="0123456789abcdef"} {print}' "$w/restart.txt" > "$k/restart.txt" ;;
      legacy) head -n 1 "$w/restart.txt" > "$k/restart.txt" ;;
      missing) rm -f "$k/restart.txt" ;;
      garbled) printf 'not a clock line\n' > "$k/restart.txt" ;;
    esac
  done
  expect_fail "ckpt-refuse-mesh" "written on mesh" 2 "$out/rm" "${mg[@]}" -init "restart:$out/k-mesh/restart.bin"
  expect_fail "ckpt-refuse-checksum" "not a pair" 2 "$out/rc" "${mg[@]}" -init "restart:$out/k-checksum/restart.bin"
  expect_fail "ckpt-refuse-missing-txt" "restart.txt is missing" 2 "$out/rx" "${mg[@]}" -init "restart:$out/k-missing/restart.bin"
  expect_fail "ckpt-refuse-garbled-txt" "restart.txt is unreadable" 2 "$out/rg" "${mg[@]}" -init "restart:$out/k-garbled/restart.bin"
  rl=$out/rl; mkdir -p "$rl"
  if run 2 "$rl" "${mg[@]}" -init "restart:$out/k-legacy/restart.bin" && grep -q "has no header" "$(logf "$rl")"; then
    printf 'PASS  %-34s (one-line restart.txt read, with the warning)\n' "ckpt-legacy"
  else printf 'FAIL  %-34s (see %s)\n' "ckpt-legacy" "$(logf "$rl")"; fail=1; fi
fi
exit $fail
