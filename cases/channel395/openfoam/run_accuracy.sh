#!/usr/bin/env bash
# Usage: run_accuracy.sh NP TAG [stock-ic]   -- long accuracy run of the stock case (O-007, T-004).
#
# Stock numerics, mesh and settings (spec/), run to t = 3*T_HALF (default 4500 = 22500 steps of dt 0.2). Fields are written at
# t = T_HALF, 2*T_HALF and 3*T_HALF, and fieldAverage restarts after every write (restartOnOutput), so the means written at
# 2*T_HALF and 3*T_HALF are the two halves [T_HALF, 2 T_HALF] and [2 T_HALF, 3 T_HALF] of the averaging window (ADR-0007).
# The first interval is the transient: its average (written at T_HALF) is not used.
# Initial field: renumbered together with the mesh ('renumberMesh -overwrite'). With "stock-ic", the stock Allrun's
# 'renumberMesh -overwrite -constant' instead, which leaves the field in blockMesh order: a cell-scrambled start (T-002).
# Output: runs/<TAG>/ (gitignored) with log.pimpleFoam on stdout too, reconstructed times, 0/C* cell centres for to_profile.py.
# Env: T_HALF, MPIRUN (default mpirun), MPIRUN_FLAGS (default --bind-to core --map-by core), DECOMP_METHOD (default simple),
#      MESH=NXxNYxNZ (cells per box instead of the stock 40x50x30; NY even, split over the two graded halves, grading kept),
#      the stock turbulent initial field mapped onto it with mapFields -consistent (A-011: refinement checks of the baseline),
#      DT (override deltaT), FOAM_SET (dictionary edits for sensitivity variants, ';'-separated FILE:ENTRY=VALUE, e.g.
#      "system/fvSolution:PIMPLE/nCorrectors=3;constant/turbulenceProperties:simulationType=laminar"). Edits are echoed and kept in log.foamSet.
# The body is one function, parsed completely before it runs, so editing this file while a run is going cannot change it
# (bash otherwise reads a script incrementally and resumes at a stale offset; that re-ran an O-007 run).
set -euo pipefail
main() {
NP="${1:?NP}"; TAG="${2:?TAG}"; IC="${3:-consistent}"
T_HALF="${T_HALF:-1500}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
: "${WM_PROJECT_DIR:?OpenFOAM environment not loaded}"
TUT="${CH395_TUTORIAL:-}"
for cand in periodicPlaneChannel channel395; do
  [ -z "$TUT" ] && [ -d "$FOAM_TUTORIALS/incompressible/pimpleFoam/LES/$cand" ] && TUT="$FOAM_TUTORIALS/incompressible/pimpleFoam/LES/$cand"
done
MPIRUN="${MPIRUN:-mpirun}"; MPIRUN_FLAGS="${MPIRUN_FLAGS:---bind-to core --map-by core}"
CASE="$HERE/runs/$TAG"
rm -rf "$CASE"; mkdir -p "$CASE"; cp -r "$TUT/." "$CASE/"; cd "$CASE"
rm -rf 0; cp -r 0.orig 0
MESH="${MESH:-}"; SRC=""
if [ -n "$MESH" ]; then
  IFS=x read -r MX MY MZ <<< "$MESH"
  [ $((MY % 2)) -eq 0 ] || { echo "run_accuracy: MESH ny must be even (two graded halves): $MESH" >&2; exit 2; }
  [ "$(grep -c '(40 25 30) simpleGrading' system/blockMeshDict)" -eq 2 ] || { echo "run_accuracy: unexpected stock blockMeshDict" >&2; exit 2; }
  # Map source: the stock mesh in blockMesh order with the stock initial field, which 0.orig stores in that order (T-002).
  SRC="$CASE.mapsrc"; rm -rf "$SRC"; mkdir -p "$SRC"; cp -r "$TUT/." "$SRC/"
  (cd "$SRC" && rm -rf 0 && cp -r 0.orig 0 && blockMesh > log.blockMesh 2>&1)
  sed -i "s/(40 25 30) simpleGrading/($MX $((MY / 2)) $MZ) simpleGrading/" system/blockMeshDict
  # The target's 0/ keeps the stock boundary conditions; its 60000-cell internal fields become uniform zero until mapFields fills them.
  gunzip -f 0/*.gz
  for f in 0/*; do
    case "$(foamDictionary -entry FoamFile/class -value "$f")" in
      volVectorField) z="uniform (0 0 0)" ;; volSymmTensorField) z="uniform (0 0 0 0 0 0)" ;;
      volTensorField) z="uniform (0 0 0 0 0 0 0 0 0)" ;; volScalarField) z="uniform 0" ;;
      *) echo "run_accuracy: no zero for field class of $f" >&2; exit 2 ;;
    esac
    foamDictionary -entry internalField -set "$z" "$f" >/dev/null
  done
fi
[ -n "${DT:-}" ] && foamDictionary -entry deltaT -set "$DT" system/controlDict >/dev/null
DT="$(foamDictionary -entry deltaT -value system/controlDict)"
: > log.foamSet
if [ -n "${FOAM_SET:-}" ]; then
  IFS=';' read -ra EDITS <<< "$FOAM_SET"
  for e in "${EDITS[@]}"; do
    f="${e%%:*}"; rest="${e#*:}"; entry="${rest%%=*}"; val="${rest#*=}"
    foamDictionary -entry "$entry" -set "$val" "$f" >/dev/null
    echo "$f: $entry = $(foamDictionary -entry "$entry" -value "$f")" | tee -a log.foamSet
  done
fi
NWRITE="$(python3 -c "print(round($T_HALF/$DT))")"
END="$(python3 -c "print(3*$T_HALF)")"
foamDictionary -entry endTime -set "$END" system/controlDict >/dev/null
foamDictionary -entry writeControl -set timeStep system/controlDict >/dev/null
foamDictionary -entry writeInterval -set "$NWRITE" system/controlDict >/dev/null
foamDictionary -entry functions/fieldAverage1/restartOnOutput -set true system/controlDict >/dev/null
blockMesh > log.blockMesh 2>&1
[ -n "$SRC" ] && mapFields "$SRC" -consistent -sourceTime 0 > log.mapFields 2>&1
if [ "$IC" = stock-ic ]; then
  renumberMesh -overwrite -constant > log.renumberMesh 2>&1
else
  renumberMesh -overwrite > log.renumberMesh 2>&1
fi
postProcess -func writeCellCentres -time 0 > log.writeCellCentres 2>&1
python3 "$HERE/check_initial_order.py" . > log.initialOrder || true
echo "# run_accuracy: np=$NP ic=$IC mesh=${MESH:-stock 40x50x30} cells=$(awk '/nCells:/{print $2; exit}' log.blockMesh) deltaT=$DT edits=[$(paste -sd";" log.foamSet)] end=$END writes every $NWRITE steps; $(tail -1 log.initialOrder)"
if [ "$NP" -gt 1 ]; then
  foamDictionary -entry numberOfSubdomains -set "$NP" system/decomposeParDict >/dev/null
  METHOD="${DECOMP_METHOD:-simple}"
  foamDictionary -entry method -set "$METHOD" system/decomposeParDict >/dev/null
  if [ "$METHOD" = simple ]; then
    read -r PY PZ < <(python3 -c "import math;n=$NP;pz=max(d for d in range(1,int(math.isqrt(n))+1) if n%d==0);print(n//pz,pz)")
    foamDictionary -entry simpleCoeffs -set "{ n (1 $PY $PZ); }" system/decomposeParDict >/dev/null 2>&1
  fi
  decomposePar -force > log.decomposePar 2>&1
  # shellcheck disable=SC2086
  $MPIRUN -np "$NP" $MPIRUN_FLAGS pimpleFoam -parallel > log.pimpleFoam 2>&1
  reconstructPar > log.reconstructPar 2>&1
else
  pimpleFoam > log.pimpleFoam 2>&1
fi
echo "# run_accuracy: done; $(grep -c '^Time =' log.pimpleFoam) steps; $(grep '^ExecutionTime' log.pimpleFoam | tail -1)"
}
main "$@"
exit
