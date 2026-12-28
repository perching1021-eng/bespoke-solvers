#!/usr/bin/env bash
# Builds reactingFoamDump: v2606's reactingFoam that logs the time of every chemistry solve and, in the step after 0.02, 0.05, 0.1, 0.2 and 0.49 s, writes
# the states before and after it as chem-TIME.txt, for chem_check (O-028). TDAC can only be measured inside a run, because its table fills up as it goes.
# The numerics are untouched. The case must write at those times (writeInterval 0.01). Usage: build_dump_app.sh WORKDIR
set -euo pipefail
: "${WM_PROJECT_DIR:?OpenFOAM environment not loaded}"
W=$1 HERE=$(cd "$(dirname "$0")" && pwd); D=$W/src-reactingFoamDump
rm -rf "$D"; mkdir -p "$D"; R=$WM_PROJECT_DIR/applications/solvers/combustion/reactingFoam
cp "$R"/*.H "$R"/reactingFoam.C "$D"; cp -r "$R/Make" "$D"; cp "$HERE"/chemDump/*.H "$D"; cd "$D"; mv reactingFoam.C reactingFoamDump.C
one(){ [ "$(grep -cF -- "$1" "$2")" = 1 ] || { echo "expected exactly one '$1' in $2"; exit 1; }; }
one 'int main(' reactingFoamDump.C; one '#include "createFieldRefs.H"' reactingFoamDump.C; one 'reaction->correct();' YEqn.H
sed -i 's|^int main(|#include "OFstream.H"\n#include "clockValue.H"\n&|; s|#include "createFieldRefs.H"|&\n    scalar dumpNext = -1;\n    const scalarList dumpTimes({0.02, 0.05, 0.1, 0.2, 0.49});|' reactingFoamDump.C
sed -i 's|^\( *\)reaction->correct();|#include "chemBefore.H"\n&\n#include "chemAfter.H"|' YEqn.H
printf 'reactingFoamDump.C\n\nEXE = %s/reactingFoamDump\n' "$W" > Make/files
wmake > log.wmake 2>&1 || { grep -nE 'error|Error' log.wmake | head -20; exit 1; }
ls -la "$W/reactingFoamDump"
