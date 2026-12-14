#!/usr/bin/env bash
# FFTW planning options (A-002, CLAUDE.md rule 10): poisson.fftw_plan + poisson.fftw_wisdom, on 4 ranks.
#   1. measure with a new wisdom file writes it (every rank's wisdom gathered on rank 0);
#   2. two measure runs that read that file are bitwise identical (plans come from wisdom, not from timing);
#   3. an unknown plan name stops the run with a message.
# Env (set by ctest, as for restart_test.sh): BIN, GRID, OUT_DIR, MPIRUN, MPIRUN_FLAGS
set -u
here=$(cd "$(dirname "$0")/.." && pwd)
cd "$here" || exit 1
. tests/mpiflags.sh   # A-066 (F1): MPIRUN_FLAGS for this launcher
out=${OUT_DIR:-build/out}/fftw
G=${GRID:-case/grid.dat}
bin=${BIN:-./build}/channel395
rm -rf "$out"; mkdir -p "$out"
W=$out/wisdom.txt
run() {  # run <outdir> [more options]
  local o=$1; shift
  mkdir -p "$o"
  # shellcheck disable=SC2086
  timeout 300 ${MPIRUN:-mpirun} -n 4 ${MPIRUN_FLAGS} "$bin" -grid "$G" -init laminar \
    -steps 10 -save 10 -stats 1000 -log 10 -out "$o" "$@" >"$o/stdout.txt" 2>&1
}
fail=0
pass() { printf 'PASS  %s\n' "$1"; }
bad() { printf 'FAIL  %s\n' "$1"; fail=1; }
run "$out/a" --set poisson.fftw_plan=measure --set "poisson.fftw_wisdom=$W"
if [ $? -eq 0 ] && [ -s "$W" ] && grep -q "bytes read, [1-9][0-9]* written" "$out/a/stdout.txt"; then
  pass "measure + new wisdom file: written ($(wc -c <"$W") bytes)"
else bad "measure + new wisdom file was not written (see $out/a/stdout.txt)"; fi
run "$out/b" --set poisson.fftw_plan=measure --set "poisson.fftw_wisdom=$W" &&
  run "$out/c" --set poisson.fftw_plan=measure --set "poisson.fftw_wisdom=$W"
if [ $? -eq 0 ] && grep -q "[1-9][0-9]* bytes read, 0 written" "$out/b/stdout.txt" &&
   cmp -s "$out/b/restart.bin" "$out/c/restart.bin"; then
  pass "measure + existing wisdom: read, not rewritten; two runs bitwise identical"
else bad "measure + existing wisdom: not read, or runs differ ($out/b vs $out/c)"; fi
run "$out/d" --set poisson.fftw_plan=fastest
if [ $? -ne 0 ] && grep -q "unknown poisson.fftw_plan" "$out/d/stdout.txt"; then
  pass "unknown plan name: stops with a message"
else bad "unknown plan name was not rejected ($out/d/stdout.txt)"; fi
exit $fail
