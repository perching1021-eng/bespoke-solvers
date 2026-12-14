#!/usr/bin/env bash
# Usage: run_baseline.sh NP STEPS [TAG]   -- one benchmark run of the stock case.
# Env SIZE = stock (default) | x4 | x16 | AxB: the domain replicated A x B times in x and z (bench/eval/spec.json performance.sizes),
# starting from the stock turbulent field tiled the same way (tile_case.py, T-018).
# Env OF_TIMING_HYGIENE = 1 (default) | 0: 1 times the solver alone, as ours is timed (ours runs with -stats and -log 1e9): the
# controlDict's function objects (the tutorial's fieldAverage1, every step) are removed, runTimeModifiable is false, and the log goes
# to log.<app> without tee (printed after the run, so run_scaling.py's parser still reads it from stdout). 0: the stock tutorial as
# before (function objects on, runTimeModifiable true, log through tee). The header line records the mode (hygiene=1/0).
# Env FOAM_SET: dictionary edits for the tuned-OpenFOAM screen (ADR-0004 rule 2; external review ITEM 2), as in run_accuracy.sh:
# ';'-separated FILE:ENTRY=VALUE, e.g. "system/fvSolution:solvers/pFinal/relTol=0.05;system/fvSolution:PIMPLE/nCorrectors=1".
# Env DECOMP_N: the simple decomposition's (nx ny nz), e.g. "2 1 2" (default: 1 x py x pz as below), or a per-NP map for a series
# over several NP, e.g. "4=2 1 2,2=2 1 1" (an NP not listed takes the default). Both are echoed as
# '# run_baseline: set ...' and '# run_baseline: decomposition ...' lines on stdout, so each run's stdout.txt records them.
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
SIZE="${SIZE:-stock}"
case "$SIZE" in
  stock) AX=1 AZ=1 ;; x4) AX=2 AZ=2 ;; x16) AX=4 AZ=4 ;;
  [1-9]*x[1-9]*) AX=${SIZE%x*} AZ=${SIZE#*x} ;;
  *) echo "run_baseline: unknown SIZE '$SIZE' (stock, x4, x16 or AxB)" >&2; exit 2 ;;
esac
[ "$AX$AZ" = 11 ] || python3 "$HERE/tile_case.py" . --ax "$AX" --az "$AZ" > log.tile_case
APP="$(foamDictionary -entry application -value system/controlDict)"
DT="$(foamDictionary -entry deltaT -value system/controlDict)"
START="$(foamDictionary -entry startTime -value system/controlDict)"
END="$(python3 -c "print($START + $STEPS*$DT)")"
foamDictionary -entry endTime -set "$END" system/controlDict >/dev/null
foamDictionary -entry writeControl -set timeStep system/controlDict >/dev/null
foamDictionary -entry writeInterval -set 100000000 system/controlDict >/dev/null
if [ -n "${FOAM_SET:-}" ]; then
  IFS=';' read -ra EDITS <<< "$FOAM_SET"
  for e in "${EDITS[@]}"; do
    f="${e%%:*}"; rest="${e#*:}"; entry="${rest%%=*}"; val="${rest#*=}"
    foamDictionary -entry "$entry" -set "$val" "$f" >/dev/null
    echo "# run_baseline: set $f: $entry = $(foamDictionary -entry "$entry" -value "$f")" | tee -a log.foamSet
  done
fi
HYG="${OF_TIMING_HYGIENE:-1}"
case "$HYG" in
  1) foamDictionary -entry functions -remove system/controlDict >/dev/null 2>&1 || true   # absent: nothing to remove
     foamDictionary -entry runTimeModifiable -set false system/controlDict >/dev/null
     if foamDictionary -entry functions -value system/controlDict >/dev/null 2>&1; then
       echo "run_baseline: function objects still present after removal" >&2; exit 2
     fi ;;
  0) ;;
  *) echo "run_baseline: OF_TIMING_HYGIENE must be 0 or 1 (got '$HYG')" >&2; exit 2 ;;
esac
blockMesh > log.blockMesh 2>&1
# Same cell numbering as the stock Allrun (bandwidth 29040 -> 1200; pRefCell refers to it), but WITHOUT -constant, so the
# 0/ fields are renumbered too. The stock 'renumberMesh -overwrite -constant' leaves 0/ in blockMesh order and pimpleFoam
# then starts from a cell-scrambled field (T-002; check with check_initial_order.py).
renumberMesh -overwrite > log.renumberMesh 2>&1
CELLS="$(awk '/nCells:/{print $2; exit}' log.blockMesh)"
echo "# run_baseline: app=$APP np=$NP steps=$STEPS deltaT=$DT cells=$CELLS size=$SIZE hygiene=$HYG" \
     "runTimeModifiable=$(foamDictionary -entry runTimeModifiable -value system/controlDict) case=$CASE"
# run the solver: hygiene 1 writes the log to a file and prints it afterwards; 0 pipes it through tee as before
solve() {
  if [ "$HYG" = 1 ]; then
    local rc=0
    "$@" > "log.$APP" 2>&1 || rc=$?
    cat "log.$APP"
    return $rc
  fi
  "$@" 2>&1 | tee "log.$APP"
}
if [ "$NP" -gt 1 ]; then
  foamDictionary -entry numberOfSubdomains -set "$NP" system/decomposeParDict >/dev/null
  # default: simple pencils (1 x py x pz), the same subdomains as our solver (scotch is a stub without ThirdParty)
  METHOD="${DECOMP_METHOD:-simple}"
  foamDictionary -entry method -set "$METHOD" system/decomposeParDict >/dev/null
  if [ "$METHOD" = simple ]; then
    read -r PY PZ < <(python3 -c "import math;n=$NP;pz=max(d for d in range(1,int(math.isqrt(n))+1) if n%d==0);print(n//pz,pz)")
    DN="${DECOMP_N:-1 $PY $PZ}"
    if [[ "$DN" == *=* ]]; then   # per-NP map: pick this NP's entry, else the default
      DM="$DN"; DN="1 $PY $PZ"
      IFS=',' read -ra DMS <<< "$DM"
      for e in "${DMS[@]}"; do [ "${e%%=*}" = "$NP" ] && DN="${e#*=}"; done
    fi
    read -r DX DY DZ <<< "$DN"
    [ "$((DX * DY * DZ))" = "$NP" ] || { echo "run_baseline: DECOMP_N '$DN' is not $NP subdomains" >&2; exit 2; }
    # v2606 ships 'coeffs', and '-set simpleCoeffs/n' fails if simpleCoeffs is absent; simpleCoeffs wins over coeffs.
    foamDictionary -entry simpleCoeffs -set "{ n ($DX $DY $DZ); }" system/decomposeParDict >/dev/null
  fi
  echo "# run_baseline: decomposition $METHOD $(foamDictionary -entry simpleCoeffs/n -value system/decomposeParDict 2>/dev/null || echo '')"
  decomposePar -force > log.decomposePar 2>&1
  # shellcheck disable=SC2086
  solve $MPIRUN -np "$NP" $MPIRUN_FLAGS "$APP" -parallel
else
  # serial, but pinned like the parallel runs: an unpinned process may land on an E-core of a hybrid CPU (T-018)
  # shellcheck disable=SC2086
  solve $MPIRUN -np 1 $MPIRUN_FLAGS "$APP"
fi
