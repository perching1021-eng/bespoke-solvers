#!/usr/bin/env bash
# Build libmpicount.so with the same MPI that OpenFOAM uses (check: which mpicc).
set -euo pipefail
cd "$(dirname "$0")"
${MPICC:-mpicc} -O2 -fPIC -Wall -Wextra -shared -o libmpicount.so mpicount.c
echo "built $(pwd)/libmpicount.so"
