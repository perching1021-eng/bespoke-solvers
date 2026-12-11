#!/usr/bin/env bash
# Which MPI functions does OpenFOAM call that libmpicount.so does NOT wrap?
# Those calls would be invisible in the counts. Reads symbol tables only (nothing runs).
# Usage: bash bench/mpicount/coverage.sh [library-or-binary]   (default: OpenFOAM's MPI libPstream.so)
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
. "$here/../foam_env.sh"
[ -f "$here/libmpicount.so" ] || bash "$here/build.sh"
target=${1:-}
if [ -z "$target" ]; then
  [ -n "${FOAM_LIBBIN:-}" ] || { echo "OpenFOAM not loaded and no target given"; exit 1; }
  target="$FOAM_LIBBIN/${FOAM_MPI:-}/libPstream.so"
  [ -f "$target" ] || target=$(find "$FOAM_LIBBIN" -name libPstream.so ! -path '*dummy*' | head -1)
fi
[ -f "$target" ] || { echo "not found: $target"; exit 1; }
used=$(nm -D --undefined-only "$target" | awk '{print $NF}' | sed 's/@.*//' | grep '^MPI_' | sort -u)
wrapped=$(nm -D --defined-only "$here/libmpicount.so" | awk '{print $NF}' | grep '^MPI_' | sort -u)
missing=$(comm -23 <(echo "$used") <(echo "$wrapped"))
echo "target: $target"
echo "MPI functions used: $(echo "$used" | grep -c .)   wrapped: $(comm -12 <(echo "$used") <(echo "$wrapped") | grep -c .)"
comms='send|recv|reduce|gather|scatter|bcast|alltoall|barrier|wait|test|probe|put|get|accumulate|fence|lock|neighbor|start'
echo; echo "NOT wrapped, communication calls (add wrappers for these to mpicount.c):"
echo "$missing" | grep -iE "$comms" | sed 's/^/  ! /' || echo "  (none)"
echo; echo "NOT wrapped, setup/bookkeeping (fine to ignore):"
echo "$missing" | grep -viE "$comms" | paste -sd' ' | fold -s -w 100 | sed 's/^/  /' || true
