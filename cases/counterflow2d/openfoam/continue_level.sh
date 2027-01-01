#!/usr/bin/env bash
# Continues a finished run from its last snapshot with other settings (O-022), e.g. smaller steps to see whether the settled flame moves.
# Usage: [ZIP=1] [NP=ranks] [SPLIT='(1 N 1)'] [APP=solver] continue_level.sh SRC OUTDIR END_TIME [FILE:ENTRY=VALUE ...]   Snapshots every 0.01 s, first step 1e-6 s. SRC must be a run_level.sh run.
set -euo pipefail
: "${WM_PROJECT_DIR:?OpenFOAM environment not loaded}"
SRC=$1 OUT=$2 END=$3; shift 3
[ -e "$OUT" ] && { echo "$OUT exists, refusing"; exit 1; }
LAST=$(cd "$SRC" && foamListTimes -latestTime); mkdir -p "$OUT"
cp -r "$SRC"/{constant,system,"$LAST"} "$OUT"; rm -rf "$OUT/$LAST/uniform"; cd "$OUT"
echo "continues $SRC from $LAST" > changes.txt
for kv in system/controlDict:startFrom=latestTime system/controlDict:endTime="$END" system/controlDict:deltaT=1e-6 "$@"; do
  f=${kv%%:*} e=${kv#*:}
  foamDictionary "$f" -entry "${e%%=*}" -set "${e#*=}" > /dev/null
  echo "$kv" >> changes.txt
done
# ZIP=1: as in run_level.sh
zip() { [ -z "${ZIP:-}" ] || foamDictionary system/controlDict -entry writeCompression -set "$1" > /dev/null; }
keep() { if [ -n "${ZIP:-}" ]; then gzip > log.reactingFoam.gz; else cat > log.reactingFoam; fi; }
A=${APP:-reactingFoam}
if [ "${NP:-1}" -gt 1 ]; then   # simple decomposition, along x unless SPLIT says otherwise, e.g. SPLIT='(1 8 1)' to give every rank a piece of the flame, as run_level.sh
  printf 'FoamFile { version 2.0; format ascii; class dictionary; object decomposeParDict; }\nnumberOfSubdomains %d;\nmethod simple;\ncoeffs { n %s; }\n' "$NP" "${SPLIT:-($NP 1 1)}" > system/decomposeParDict
  zip on; decomposePar -latestTime > log.decomposePar 2>&1
  mpirun --bind-to none -np "$NP" "$A" -parallel 2>&1 | keep
  zip off; reconstructPar -newTimes > log.reconstructPar 2>&1
else
  "$A" 2>&1 | keep
fi
