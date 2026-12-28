#!/usr/bin/env bash
# Run one counterFlowFlame2D variant over its full 0.5 s with the profiled app, serial (O-021). Tutorial settings unchanged;
# added: profiling, and function objects that log per-step min/max and the outlet's in/outflow (they do not affect the solution,
# and profiling reports their time separately). Usage: run_split.sh VARIANT APP OUTDIR [NX NY]
set -euo pipefail
: "${WM_PROJECT_DIR:?OpenFOAM environment not loaded}"
V=$1 APP=$2 OUT=$3 NX=${4:-100} NY=${5:-40}
[ -e "$OUT" ] && { echo "$OUT exists, refusing"; exit 1; }
mkdir -p "$(dirname "$OUT")"; cp -r "$WM_PROJECT_DIR/tutorials/combustion/reactingFoam/laminar/$V" "$OUT"; cd "$OUT"
sed -i "s/(100 40 1)/($NX $NY 1)/" system/blockMeshDict; grep -q "($NX $NY 1)" system/blockMeshDict
cat >> system/controlDict <<'EOD'

profiling { active true; }
functions
{
    minmax { type fieldMinMax; libs (fieldFunctionObjects); fields (T p U); location no; log false; writeControl timeStep; writeInterval 1; }
    outletSum { type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name outlet; operation sum; fields (phi); writeFields false; log false; writeControl timeStep; writeInterval 1; }
    outletMag { $outletSum; operation sumMag; }
}
EOD
blockMesh > log.blockMesh 2>&1
{ uname -r; grep -m1 "model name" /proc/cpuinfo; cat /proc/loadavg; date -u +%FT%TZ; } > state.txt
rc=0; "$APP" > log.reactingFoam 2>&1 || rc=$?
{ cat /proc/loadavg; date -u +%FT%TZ; } >> state.txt
exit $rc
