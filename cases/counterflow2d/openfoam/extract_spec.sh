#!/usr/bin/env bash
# Snapshot the three counterFlowFlame2D tutorials into cases/counterflow2d/openfoam/spec/<variant>/ (O-021).
# Light: blockMesh + checkMesh on 4000 cells. The GRI mechanism and thermo files are recorded by sha256, not copied.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
: "${WM_PROJECT_DIR:?OpenFOAM environment not loaded (source .../etc/bashrc)}"
REL=tutorials/combustion/reactingFoam/laminar
WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT
one() {
  local v="$1" src="$WM_PROJECT_DIR/$REL/$1" w="$WORK/$1" out="$HERE/spec/$1" f
  [ -d "$src" ] || { echo "tutorial not found: $REL/$v" >&2; return 1; }
  cp -r "$src" "$w"; mkdir -p "$out"
  (cd "$w" && blockMesh > log.blockMesh 2>&1 && checkMesh > log.checkMesh 2>&1)
  (cd "$w" && find 0 constant system -type f ! -path 'constant/polyMesh/*' ! -name '*GRI' | sort) | while read -r f; do
    mkdir -p "$out/$(dirname "$f")"; cp "$w/$f" "$out/$f"
  done
  {
    echo "OpenFOAM: ${WM_PROJECT}-${WM_PROJECT_VERSION} (${WM_COMPILE_OPTION:-?}, ${WM_COMPILER:-?}, ${WM_MPLIB:-?})"
    echo "tutorial: \$WM_PROJECT_DIR/$REL/$v"
    echo "--- files recorded by sha256 only"
    (cd "$src" && find . -name '*GRI' -type f | sort | xargs -r sha256sum)
    echo "--- checkMesh summary"
    grep -E "^\s*(points|faces|cells|boundary patches):|bounding box|Max aspect ratio|Mesh non-orthogonality" "$w/log.checkMesh"
  } > "$out/SUMMARY.txt"
}
pids=()
for v in counterFlowFlame2D counterFlowFlame2D_GRI counterFlowFlame2D_GRI_TDAC; do one "$v" & pids+=($!); done
for p in "${pids[@]}"; do wait "$p"; done
echo "spec written to $HERE/spec"
