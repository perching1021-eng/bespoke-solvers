#!/usr/bin/env bash
# Check libmpicount.so against a program with known MPI call counts (2 ranks, ~2 s).
# Usage: bash bench/mpicount/selftest.sh      -> prints PASS or the mismatching rows
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
[ -f "$here/libmpicount.so" ] || bash "$here/build.sh"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
${MPICC:-mpicc} -O1 -o "$tmp/selftest" "$here/selftest.c"
mpirun -np 2 -x LD_PRELOAD="$here/libmpicount.so" -x MPICOUNT_DIR="$tmp" "$tmp/selftest"
fail=0
check() {  # rank call count [bytes]
  local row; row=$(awk -F'\t' -v c="$2" '$1==c {print $2" "$3}' "$tmp/mpicount.$1.tsv")
  local want="$3 ${4:-0}"
  if [ "$row" != "$want" ]; then echo "FAIL rank $1 $2: got '$row', want '$want'"; fail=1; fi
}
for r in 0 1; do
  check $r Allreduce 3 24; check $r Isend 2 16; check $r Irecv 2; check $r Waitall 1
  check $r Waitany 2; check $r Sendrecv 1 8; check $r Barrier 1
done
check 0 Bcast 1 16; check 1 Bcast 1 0
[ $fail = 0 ] && echo "PASS: mpicount counts match the known call pattern" || exit 1
