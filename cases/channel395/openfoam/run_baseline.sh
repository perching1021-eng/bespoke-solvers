#!/usr/bin/env bash
# Usage: run_baseline.sh NP STEPS [TAG]   -- one benchmark run of the stock case.
set -euo pipefail
NP="${1:?NP}"; STEPS="${2:?STEPS}"; TAG="${3:-run}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
: "${WM_PROJECT_DIR:?OpenFOAM environment not loaded}"
TUT="${CH395_TUTORIAL:-$FOAM_TUTORIALS/incompressible/pimpleFoam/LES/channel395}"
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
echo "# run_baseline: app=$APP np=$NP steps=$STEPS deltaT=$DT case=$CASE"
if [ "$NP" -gt 1 ]; then
  foamDictionary -entry numberOfSubdomains -set "$NP" system/decomposeParDict >/dev/null
  foamDictionary -entry method -set "${DECOMP_METHOD:-scotch}" system/decomposeParDict >/dev/null
  decomposePar -force > log.decomposePar 2>&1
  # shellcheck disable=SC2086
  $MPIRUN -np "$NP" $MPIRUN_FLAGS "$APP" -parallel 2>&1 | tee "log.$APP"
else
  "$APP" 2>&1 | tee "log.$APP"
fi
