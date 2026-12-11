#!/usr/bin/env bash
# Usage: run_baseline.sh NP STEPS [TAG]   -- one benchmark run of the stock case.
set -euo pipefail
NP="${1:?NP}"; STEPS="${2:?STEPS}"; TAG="${3:-run}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
: "${WM_PROJECT_DIR:?OpenFOAM environment not loaded}"
# v2606 renamed channel395 -> periodicPlaneChannel (same mesh and settings; git show c0d11ea:archive/sproj-2026-12/notes/07-channel395-reference-spec.md)
TUT="${CH395_TUTORIAL:-}"
for cand in periodicPlaneChannel channel395; do
  [ -z "$TUT" ] && [ -d "$FOAM_TUTORIALS/incompressible/pimpleFoam/LES/$cand" ] && TUT="$FOAM_TUTORIALS/incompressible/pimpleFoam/LES/$cand"
done
MPIRUN="${MPIRUN:-mpirun}"; MPIRUN_FLAGS="${MPIRUN_FLAGS:---bind-to core --map-by core}"
CASE="$HERE/runs/${TAG}-np${NP}"
rm -rf "$CASE"; mkdir -p "$CASE"; cp -r "$TUT/." "$CASE/"; cd "$CASE"
[ -d 0 ] || { [ -d 0.orig ] && cp -r 0.orig 0; }
APP="$(foamDictionary -entry application -value system/controlDict)"
DT="$(foamDictionary -entry deltaT -value system/controlDict)"
START="$(foamDictionary -entry startTime -value system/controlDict)"
END="$(python3 -c "print($START + $STEPS*$DT)")"
foamDictionary -entry endTime -set "$END" system/controlDict >/dev/null
foamDictionary -entry writeControl -set timeStep system/controlDict >/dev/null
foamDictionary -entry writeInterval -set 100000000 system/controlDict >/dev/null
blockMesh > log.blockMesh 2>&1
# Same cell numbering as the stock Allrun (bandwidth 29040 -> 1200; pRefCell refers to it), but WITHOUT -constant, so the
# 0/ fields are renumbered too. The stock 'renumberMesh -overwrite -constant' leaves 0/ in blockMesh order and pimpleFoam
# then starts from a cell-scrambled field (T-002; check with check_initial_order.py).
renumberMesh -overwrite > log.renumberMesh 2>&1
echo "# run_baseline: app=$APP np=$NP steps=$STEPS deltaT=$DT case=$CASE"
if [ "$NP" -gt 1 ]; then
  foamDictionary -entry numberOfSubdomains -set "$NP" system/decomposeParDict >/dev/null
  # default: simple pencils (1 x py x pz), the same subdomains as our solver (scotch is a stub without ThirdParty)
  METHOD="${DECOMP_METHOD:-simple}"
  foamDictionary -entry method -set "$METHOD" system/decomposeParDict >/dev/null
  if [ "$METHOD" = simple ]; then
    read -r PY PZ < <(python3 -c "import math;n=$NP;pz=max(d for d in range(1,int(math.isqrt(n))+1) if n%d==0);print(n//pz,pz)")
    # v2606 ships 'coeffs', and '-set simpleCoeffs/n' fails if simpleCoeffs is absent; simpleCoeffs wins over coeffs.
    foamDictionary -entry simpleCoeffs -set "{ n (1 $PY $PZ); }" system/decomposeParDict >/dev/null
  fi
  decomposePar -force > log.decomposePar 2>&1
  # shellcheck disable=SC2086
  $MPIRUN -np "$NP" $MPIRUN_FLAGS "$APP" -parallel 2>&1 | tee "log.$APP"
else
  "$APP" 2>&1 | tee "log.$APP"
fi
