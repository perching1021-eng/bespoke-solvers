#!/usr/bin/env bash
# Which MPI functions does a library or binary import that libmpicount.so does NOT wrap? Those calls would be invisible in
# the counts. Reads symbol tables only; nothing runs. Importing is not calling: to see what really runs, count a short run with
# the shim (O-008).
# Usage: bash bench/mpicount/coverage.sh [library-or-binary]   (default: OpenFOAM's MPI libPstream.so; needs its bashrc sourced)
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
[ -f "$here/libmpicount.so" ] || make -s -C "$here" libmpicount.so
target=${1:-}
if [ -z "$target" ]; then
  [ -n "${FOAM_LIBBIN:-}" ] || { echo "OpenFOAM not loaded and no target given"; exit 2; }
  target="$FOAM_LIBBIN/${FOAM_MPI:-}/libPstream.so"
  [ -f "$target" ] || target=$(find "$FOAM_LIBBIN" -name libPstream.so ! -path '*dummy*' | head -1)
fi
[ -f "$target" ] || { echo "not found: $target"; exit 2; }
used=$(nm -D --undefined-only "$target" | awk '{print $NF}' | sed 's/@.*//' | grep '^MPI_' | sort -u)
wrapped=$(nm -D --defined-only "$here/libmpicount.so" | awk '{print $NF}' | grep '^MPI_' | sort -u)
missing=$(comm -23 <(echo "$used") <(echo "$wrapped"))
echo "target: $target"
echo "MPI functions imported: $(echo "$used" | grep -c .)   wrapped: $(comm -12 <(echo "$used") <(echo "$wrapped") | grep -c .)"
# communication = moves data or synchronises ranks; File_* (MPI-IO) is listed separately
comms='send|recv|reduce|gather|scatter|bcast|alltoall|barrier|wait|test|probe|put|get_accumulate|accumulate|fetch|compare_and_swap|fence|lock|flush|sync|neighbor|start|scan|^MPI_Get$'
bad=$(echo "$missing" | grep -v '^MPI_File_' | grep -iE "$comms" || true)
echo; echo "NOT wrapped, communication calls (add wrappers to mpicount.c):"
[ -n "$bad" ] && echo "$bad" | sed 's/^/  ! /' || echo "  (none)"
echo; echo "NOT wrapped, MPI-IO (only used when writing with collated I/O):"
echo "$missing" | grep '^MPI_File_' | paste -sd' ' | fold -s -w 100 | sed 's/^/  /' || true
echo; echo "NOT wrapped, setup/bookkeeping (fine to ignore):"
echo "$missing" | grep -v '^MPI_File_' | grep -viE "$comms" | paste -sd' ' | fold -s -w 100 | sed 's/^/  /' || true
[ -z "$bad" ]
