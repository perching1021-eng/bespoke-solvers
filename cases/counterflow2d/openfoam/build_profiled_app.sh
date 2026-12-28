#!/usr/bin/env bash
# Build reactingFoamProf: v2606's reactingFoam plus OpenFOAM's own profiling triggers around each phase (O-021).
# Only addProfiling/endProfiling lines are added, so the numerics are untouched. Usage: build_profiled_app.sh WORKDIR
set -euo pipefail
: "${WM_PROJECT_DIR:?OpenFOAM environment not loaded}"
W="$1/src-reactingFoamProf"; rm -rf "$W"; mkdir -p "$W/Make"
SRC="$WM_PROJECT_DIR/applications/solvers/combustion/reactingFoam"
cp "$SRC"/*.H "$SRC/reactingFoam.C" "$W/"; cp "$SRC/Make/options" "$W/Make/"
printf 'reactingFoam.C\n\nEXE = %s/reactingFoamProf\n' "$1" > "$W/Make/files"
cd "$W"
sed -i -e 's|^\( *\)#include "UEqn.H"|\1addProfiling(phU, "phase::momentum");\n&\n\1endProfiling(phU);|' \
       -e 's|^\( *\)#include "YEqn.H"|\1addProfiling(phY, "phase::species");\n&\n\1endProfiling(phY);|' \
       -e 's|^\( *\)#include "EEqn.H"|\1addProfiling(phE, "phase::energy");\n&\n\1endProfiling(phE);|' \
       -e 's|^\( *\)#include "pEqn.H"|\1addProfiling(phP, "phase::pressure");\n&\n\1endProfiling(phP);|' reactingFoam.C
sed -i -e 's|^\( *\)reaction->correct();|\1addProfiling(phC, "phase::chemistry");\n&\n\1endProfiling(phC);|' YEqn.H
[ "$(grep -c addProfiling reactingFoam.C)" = 4 ] && [ "$(grep -c addProfiling YEqn.H)" = 1 ] || { echo "instrumentation failed"; exit 1; }
wmake > "$1/log.wmake" 2>&1 || { tail -20 "$1/log.wmake"; exit 1; }
ls -la "$1/reactingFoamProf"
