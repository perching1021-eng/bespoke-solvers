#!/usr/bin/env bash
# O-039: the eight builds, each from its own checkout. Usage: build.sh REPO DIR     (check that compiler and flags are those of the scored binary)
set -euo pipefail; repo=$1; mkdir -p "$2"; dir=$(cd "$2" && pwd)
tree() { [ -e "$dir/$1" ] || git -C "$repo" worktree add --detach "$dir/$1" "$2"; }
make() { cmake -S "$dir/$1/solvers/counterflow2d" -B "$dir/build/$2" -DCMAKE_BUILD_TYPE=Release "${@:3}" > "$dir/$2.log"; cmake --build "$dir/build/$2" -j 8 >> "$dir/$2.log"; ctest --test-dir "$dir/build/$2" | tail -3; }
mkdir -p "$dir/build"
tree frozen 08a2fbcc; tree rows 98d87707; tree halo 68cf5028; tree v2 92412a28; tree chem 2c3b3c64
for v in frozen rows halo v2; do make $v $v; done
n=${LANES:?doubles per vector of this machine: 8 with AVX-512, 4 with AVX2}
make chem c64    -DCF2D_LANES=$n        -DCF2D_CHEM_MATRIX64=ON     # (a) n cells per batch, as v2
make chem c64w   -DCF2D_LANES=$((2*n))  -DCF2D_CHEM_MATRIX64=ON     # (b) 2n cells
make chem c32    -DCF2D_LANES=$n                                    # (c) 2n cells
make chem c32w   -DCF2D_LANES=$((2*n))                              # (d) 4n cells
