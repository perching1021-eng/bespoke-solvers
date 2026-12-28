#!/usr/bin/env bash
# Builds reactingFoamBal: v2606's reactingFoam with the balanced coupling for the one-reaction case (O-022 reference build).
# Usage: build_balanced_app.sh WORKDIR. The stock sources are copied and three places change: the ODE class, the source terms, the transport rates.
set -euo pipefail
: "${WM_PROJECT_DIR:?OpenFOAM environment not loaded}"
W=$1 HERE=$(cd "$(dirname "$0")" && pwd); D=$W/src-reactingFoamBal
[ "$WM_PROJECT_VERSION" = v2606 ] || { echo "written for v2606, found $WM_PROJECT_VERSION"; exit 1; }
rm -rf "$D"; mkdir -p "$D"; R=$WM_PROJECT_DIR/applications/solvers/combustion/reactingFoam
cp "$R"/*.H "$R"/reactingFoam.C "$D"; cp -r "$R/Make" "$D"; cp "$HERE"/balanced/*.H "$D"; cd "$D"; mv reactingFoam.C reactingFoamBal.C
one(){ [ "$(grep -cF -- "$1" "$2")" = 1 ] || { echo "expected exactly one '$1' in $2"; exit 1; }; }
one '#include "createFieldRefs.H"' reactingFoamBal.C; one 'int main(' reactingFoamBal.C; one '#include "EEqn.H"' reactingFoamBal.C
one 'reaction->correct();' YEqn.H; one 'Qdot = reaction->Qdot();' YEqn.H; one 'reaction->R(Yi)' YEqn.H
sed -i 's|^int main(|#include "ODESystem.H"\n#include "ODESolver.H"\n#include "thermodynamicConstants.H"\n#include "balancedChemistry.H"\n&|; s|#include "createFieldRefs.H"|&\n    #include "createBalanced.H"|; s|#include "EEqn.H"|&\n            #include "transportRates.H"|' reactingFoamBal.C
sed -i 's|reaction->correct();|#include "solveBalanced.H"|; s|Qdot = reaction->Qdot();||; s|reaction->R(Yi)|nuM[i]*burn|' YEqn.H
printf 'reactingFoamBal.C\n\nEXE = %s/reactingFoamBal\n' "$W" > Make/files
wmake > log.wmake 2>&1 || { grep -nE 'error|Error' log.wmake | head -20; exit 1; }
ls -la "$W/reactingFoamBal"
