#!/usr/bin/env bash
# One accuracy run of a counterFlowFlame2D variant (O-022): any mesh, any dictionary change, stock reactingFoam, full 0.5 s.
# Usage: run_level.sh VARIANT OUTDIR NX NY [FILE:ENTRY=VALUE ...]   e.g. system/controlDict:maxCo=0.1
# Differences from the tutorial: snapshots every 0.01 s with 12 digits (stock: 0.05 s, 6 digits), plus the entries given.
set -euo pipefail
: "${WM_PROJECT_DIR:?OpenFOAM environment not loaded}"
V=$1 OUT=$2 NX=$3 NY=$4; shift 4
[ -e "$OUT" ] && { echo "$OUT exists, refusing"; exit 1; }
mkdir -p "$(dirname "$OUT")"; cp -r "$WM_PROJECT_DIR/tutorials/combustion/reactingFoam/laminar/$V" "$OUT"; cd "$OUT"
sed -i "s/(100 40 1)/($NX $NY 1)/" system/blockMeshDict; grep -q "($NX $NY 1)" system/blockMeshDict
for kv in system/controlDict:writeInterval=0.01 system/controlDict:writePrecision=12 "$@"; do
  f=${kv%%:*} e=${kv#*:}
  foamDictionary "$f" -entry "${e%%=*}" -set "${e#*=}" > /dev/null
  echo "$kv" >> changes.txt
done
blockMesh > log.blockMesh 2>&1
reactingFoam > log.reactingFoam 2>&1
