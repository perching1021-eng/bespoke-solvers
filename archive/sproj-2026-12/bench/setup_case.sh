#!/usr/bin/env bash
# Prepare a benchmark copy of the channel395 tutorial with a refined mesh.
#
# Usage:  bash bench/setup_case.sh [FACTOR] [NSTEPS]
#   FACTOR  mesh refinement per direction (default 2.5: the 60k-cell tutorial becomes ~0.93M cells)
#   NSTEPS  time steps per benchmark run   (default 60)
# Env:    KEEP_FUNCTIONS=1  keep the tutorial's function objects (fieldAverage etc.)
#         SOURCE=<case dir> map the initial fields from that case's latest time instead
#                           of the tutorial's start field, e.g. cases/foam-baseline (developed
#                           turbulence at t = 4000), so pressure-solver iteration counts
#                           are those of turbulent flow (added 2026-12-11)
#
# Works with both distributions: it copies the tutorial that ships with YOUR
# install instead of hard-coding case files. Untested on a real install (written
# from a sandbox) - if a step fails, the message says which one.
set -euo pipefail
FACTOR=${1:-2.5}
NSTEPS=${2:-60}
here=$(cd "$(dirname "$0")/.." && pwd)
cases=$here/cases
die() { echo "ERROR: $*" >&2; exit 1; }
. "$here/bench/foam_env.sh"   # loads OpenFOAM if the calling shell has not

[ -n "${WM_PROJECT_VERSION:-}" ] || die "OpenFOAM not found: install it, or set FOAM_BASHRC=<install>/etc/bashrc"
tut=$(find "$FOAM_TUTORIALS" -maxdepth 6 -type d \( -name channel395 -o -name periodicPlaneChannel \) | head -1)
[ -n "$tut" ] || die "channel395 (or periodicPlaneChannel) not found under $FOAM_TUTORIALS"
echo "tutorial: $tut"

find_bmd() {  # blockMeshDict lives in system/ (new) or constant/polyMesh/ (old)
  for f in "$1/system/blockMeshDict" "$1/constant/polyMesh/blockMeshDict"; do
    [ -f "$f" ] && { echo "$f"; return; }
  done
  die "no blockMeshDict in $1"
}
restore0() {  # make sure a 0/ directory with field files exists
  if [ ! -d "$1/0" ] && [ -d "$1/0.orig" ]; then cp -r "$1/0.orig" "$1/0"; fi
  [ -d "$1/0" ] || die "no 0/ or 0.orig/ in $1"
}

mkdir -p "$cases"

# ---- 1. base case: the tutorial as shipped (its 0/ may hold a developed field)
base=$cases/base
if [ ! -d "$base/constant/polyMesh/points" ] && [ ! -f "$base/constant/polyMesh/points.gz" ]; then
  rm -rf "$base"; cp -r "$tut" "$base"
  restore0 "$base"
  (cd "$base" && blockMesh > log.blockMesh 2>&1) || die "blockMesh failed in base (see $base/log.blockMesh)"
fi

# ---- 2. refined case
dst=$cases/channel-f${FACTOR}${SOURCE:+-dev}
rm -rf "$dst"; cp -r "$tut" "$dst"
rm -rf "$dst/0"
[ -d "$dst/0.orig" ] || cp -r "$base/0" "$dst/0.orig"   # fall back to base fields as templates
cp -r "$dst/0.orig" "$dst/0"

bmd=$(find_bmd "$dst")
python3 - "$bmd" "$FACTOR" <<'PY'
import re, sys
path, f = sys.argv[1], float(sys.argv[2])
s = open(path).read()
pat = re.compile(r'(hex\s*\([^)]*\)\s*\()\s*(\d+)\s+(\d+)\s+(\d+)\s*(\))')
n = 0
def rep(m):
    global n; n += 1
    a, b, c = (max(1, round(int(x) * f)) for x in m.group(2, 3, 4))
    return f"{m.group(1)}{a} {b} {c}{m.group(5)}"
s2 = pat.sub(rep, s)
if n == 0:
    sys.exit("could not find 'hex (...) (nx ny nz)' blocks to refine in " + path)
open(path, "w").write(s2)
print(f"refined {n} block(s) by factor {f}")
PY
(cd "$dst" && blockMesh > log.blockMesh 2>&1) || die "blockMesh failed (see $dst/log.blockMesh)"

# ---- 3. initial field: map the base case's field onto the fine mesh
# mapFields reads the target's fields before overwriting them: a nonuniform list sized
# for the tutorial mesh (k, nut, p, U ship that way) makes it fail on a refined mesh.
# Replace such lists by uniform zeros (boundary conditions kept); gzipped files too.
python3 - "$dst/0" <<'PY'
import glob, gzip, os, re, sys
zero = {"scalar": "0", "vector": "(0 0 0)", "symmTensor": "(0 0 0 0 0 0)", "tensor": "(0 0 0 0 0 0 0 0 0)"}
pat = re.compile(r"internalField\s+nonuniform\s+List<(\w+)>\s*\d+\s*\(.*?\)\s*;", re.S)
for f in glob.glob(os.path.join(sys.argv[1], "*")):
    gz = f.endswith(".gz")
    s = (gzip.open(f, "rt") if gz else open(f)).read()
    s2 = pat.sub(lambda m: f"internalField   uniform {zero[m.group(1)]};", s)
    if s2 != s:
        out = f[:-3] if gz else f
        open(out, "w").write(s2)
        if gz:
            os.remove(f)
        print("reset to uniform:", os.path.basename(out))
PY
src=$(cd "${SOURCE:-$base}" && pwd)
if (cd "$dst" && mapFields "$src" -consistent -sourceTime latestTime > log.mapFields 2>&1); then
  echo "mapped initial fields from $src (latest time)"
else
  # 0/ was copied from the tutorial; if any field is nonuniform it is sized for the
  # tutorial mesh, and the solver would crash on the refined mesh
  if zgrep -qE '^internalField\s+nonuniform' "$dst"/0/* 2>/dev/null; then
    die "mapFields failed (see $dst/log.mapFields) and 0/ holds nonuniform fields sized for the tutorial mesh"
  fi
  echo "WARNING: mapFields failed (see $dst/log.mapFields); using the uniform 0.orig fields"
fi
if grep -qE '^internalField\s+uniform' "$dst/0/U" 2>/dev/null; then
  echo "WARNING: 0/U is uniform -> the flow is laminar at the start, so pressure-solver"
  echo "         iteration counts will NOT be representative of turbulent channel flow."
  echo "         See bench/README.md 'spin-up' before trusting iteration-count data."
fi

# ---- 4. controlDict for benchmarking
cd "$dst"
fd() { foamDictionary "$@" system/controlDict > /dev/null; }
dt0=$(foamDictionary -entry deltaT -value system/controlDict)
dt=$(python3 -c "print(f'{$dt0/$FACTOR:.6g}')")
endt=$(python3 -c "print(f'{$dt*$NSTEPS:.6g}')")
fd -entry deltaT -set "$dt"
fd -entry startFrom -set startTime
fd -entry startTime -set 0
fd -entry stopAt -set endTime
fd -entry endTime -set "$endt"
fd -entry writeControl -set timeStep
fd -entry writeInterval -set "$NSTEPS"
fd -entry runTimeModifiable -set false     # no per-step file-change checks
foamDictionary -entry adjustTimeStep -value system/controlDict >/dev/null 2>&1 && fd -entry adjustTimeStep -set no
if [ "${KEEP_FUNCTIONS:-0}" != 1 ]; then
  fd -entry functions -remove 2>/dev/null || fd -entry functions -set "{}" || echo "WARNING: could not disable function objects"
fi
case "$WM_PROJECT_VERSION" in v*)        # ESI only: built-in per-section timers
  printf '\nprofiling\n{\n    active      true;\n    cpuInfo     false;\n    memInfo     false;\n    sysInfo     false;\n}\n' >> system/controlDict ;;
esac

ncells=$(grep -ao 'nCells:[0-9]*' constant/polyMesh/owner* 2>/dev/null | head -1 | cut -d: -f2 || true)
app=$(foamDictionary -entry application -value system/controlDict)
cat > benchcase.info <<EOF
factor=$FACTOR
nsteps=$NSTEPS
deltaT=$dt
endTime=$endt
nCells=${ncells:-unknown}
application=$app
openfoam=$WM_PROJECT_VERSION
EOF
echo "ready: $dst"; cat benchcase.info
