#!/usr/bin/env bash
# One accuracy run of a counterFlowFlame2D variant (O-022): any mesh, any dictionary change, full 0.5 s. Stock reactingFoam unless APP names another solver.
# Usage: [TIGHT=1] [ZIP=1] [NP=ranks] [SPLIT='(1 N 1)'] [APP=solver] run_level.sh VARIANT OUTDIR NX NY [FILE:ENTRY=VALUE ...]   e.g. system/controlDict:maxCo=0.1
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
# TIGHT=1: linear solvers to round-off level. With the tutorial's absolute tolerance of 1e-6, small steps start below it and get zero iterations.
# foamDictionary rewrites 1e-6 as 1e-06 when an entry above touches fvSolution, so every spelling is matched and the result is checked.
if [ -n "${TIGHT:-}" ]; then
  sed -i -E 's/^( *tolerance +)1e-0?6;/\11e-12;/; s/^( *relTol +)0\.1;/\10.01;/' system/fvSolution
  foamDictionary system/fvSolution -entry solvers/p/tolerance -set 1e-9 > /dev/null
  foamDictionary system/fvSolution -entry solvers/pFinal/tolerance -set 1e-9 > /dev/null
  got=$(grep -oE '^ *tolerance +[^;]+' system/fvSolution | awk '{print $2 + 0}' | sort | uniq -c | xargs)
  [ "$got" = "2 1e-09 3 1e-12" ] || { echo "TIGHT not applied everywhere: $got"; exit 1; }
  echo "system/fvSolution: TIGHT" >> changes.txt
fi
blockMesh > log.blockMesh 2>&1
# ZIP=1: the ranks' own files and the log are written compressed (log.reactingFoam.gz), the snapshots put together again are not. Same numbers, about half the disk space.
zip() { [ -z "${ZIP:-}" ] || foamDictionary system/controlDict -entry writeCompression -set "$1" > /dev/null; }
keep() { if [ -n "${ZIP:-}" ]; then gzip > log.reactingFoam.gz; else cat > log.reactingFoam; fi; }
A=${APP:-reactingFoam}
if [ "${NP:-1}" -gt 1 ]; then   # NP ranks, simple decomposition, along x unless SPLIT says otherwise, e.g. SPLIT='(1 8 1)' to give every rank a piece of the flame; the snapshots are put together again afterwards
  printf 'FoamFile { version 2.0; format ascii; class dictionary; object decomposeParDict; }\nnumberOfSubdomains %d;\nmethod simple;\ncoeffs { n %s; }\n' "$NP" "${SPLIT:-($NP 1 1)}" > system/decomposeParDict
  zip on; decomposePar > log.decomposePar 2>&1
  mpirun --bind-to none -np "$NP" "$A" -parallel 2>&1 | keep
  zip off; reconstructPar > log.reconstructPar 2>&1
else
  "$A" 2>&1 | keep
fi
