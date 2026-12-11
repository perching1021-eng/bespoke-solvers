#!/usr/bin/env bash
# Snapshot the stock channel395 tutorial into cases/channel395/openfoam/spec/ (T-002).
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
: "${WM_PROJECT_DIR:?OpenFOAM environment not loaded (source .../etc/bashrc)}"
# v2606 renamed channel395 -> periodicPlaneChannel (same mesh and settings; git show c0d11ea:archive/sproj-2026-12/notes/07-channel395-reference-spec.md)
TUT="${CH395_TUTORIAL:-}"
for cand in periodicPlaneChannel channel395; do
  [ -z "$TUT" ] && [ -d "$FOAM_TUTORIALS/incompressible/pimpleFoam/LES/$cand" ] && TUT="$FOAM_TUTORIALS/incompressible/pimpleFoam/LES/$cand"
done
[ -d "$TUT" ] || { echo "tutorial not found: $TUT (set CH395_TUTORIAL)"; exit 1; }
WORK="$HERE/runs/spec-src"; OUT="$HERE/spec"
rm -rf "$WORK"; mkdir -p "$WORK" "$OUT"; cp -r "$TUT/." "$WORK/"
cd "$WORK"
[ -d 0 ] || { [ -d 0.orig ] && cp -r 0.orig 0; }
blockMesh > log.blockMesh 2>&1
checkMesh > log.checkMesh 2>&1 || true
for f in system/blockMeshDict system/controlDict system/fvSchemes system/fvSolution system/decomposeParDict \
         system/fvOptions constant/fvOptions constant/transportProperties constant/turbulenceProperties \
         constant/momentumTransport Allrun Allclean; do
  [ -f "$f" ] && { mkdir -p "$OUT/$(dirname "$f")"; cp "$f" "$OUT/$f"; }
done
ls -R 0 > "$OUT/initial-fields.txt" 2>/dev/null || true
{
  echo "OpenFOAM: ${WM_PROJECT}-${WM_PROJECT_VERSION} (${WM_COMPILE_OPTION:-?}, ${WM_COMPILER:-?}, ${WM_MPLIB:-?})"
  echo "tutorial: $TUT"
  echo "date: $(date -u +%FT%TZ)"
  echo "application: $(foamDictionary -entry application -value system/controlDict 2>/dev/null || echo ?)"
  echo "deltaT: $(foamDictionary -entry deltaT -value system/controlDict 2>/dev/null || echo ?)"
  echo "endTime: $(foamDictionary -entry endTime -value system/controlDict 2>/dev/null || echo ?)"
  echo "--- checkMesh summary"; grep -E "^\s*(points|faces|cells|boundary patches):" log.checkMesh || true
  grep -E "bounding box|Max aspect ratio|Mesh non-orthogonality" log.checkMesh || true
} | tee "$OUT/SUMMARY.txt"
echo "spec written to $OUT -- now fill the Case facts table in cases/channel395/README.md"
