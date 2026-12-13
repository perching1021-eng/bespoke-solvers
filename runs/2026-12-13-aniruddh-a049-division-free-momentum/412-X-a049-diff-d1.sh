#!/usr/bin/env bash
# A-049 follow-up (untimed, seconds): why recip vs default differs by ~1e-10 relative after 40 steps (407), not the < 1e-12 expected.
# Hypothesis (written before this runs, 16:5x UTC): the mixed-precision multigrid (FP32 correction) turns 1-ulp FP64 differences into FP32
# rounding flips (~6e-8 of the correction). Prediction: mg_precision=double and poisson.solver=fft give max rel diff <= 1e-12; mixed ~1e-10 (as 407).
# Uses results/build-a049 (3ce2381, built by job 408 on this machine). C1 base 40x50x48, np 4, 40 steps from laminar, as job 407.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a049-diff-d1; mkdir -p $O; B=$R/results/build-a049
git -C results/wt-a049 log --oneline -1 | cut -c1-80 | tee $O/commit.txt
python3 results/wt-a049/solvers/channel395/tools/make_grid.py --nx 40 --ny 50 --nz 48 -o $O/grid-c1b.dat > /dev/null
MG="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2"
one() { local tag=$1; shift; OMP_NUM_THREADS=1 mpirun -n 4 --map-by pe-list=0,1,2,3:ordered $B/channel395 -grid $O/grid-c1b.dat -init laminar \
  --set time.cfl=1.0 "$@" -steps 40 -stats 1000000000 -log 1000000000 -save 40 -out $O/$tag > $O/$tag.stdout 2>&1 || echo "run $tag rc=$?"; }
for v in mixed double; do
  one mg$v-def $MG --set poisson.mg_precision=$v; one mg$v-rcp $MG --set poisson.mg_precision=$v --set momentum.reciprocal=true; done
one fft-def --set poisson.solver=fft; one fft-rcp --set poisson.solver=fft --set momentum.reciprocal=true
python3 - $O <<'PY'
import array, sys
from pathlib import Path
O = Path(sys.argv[1])
for s in ("mgmixed", "mgdouble", "fft"):
    try:
        a = array.array('d'); b = array.array('d')
        a.frombytes(open(O / f"{s}-def/restart.bin", "rb").read()); b.frombytes(open(O / f"{s}-rcp/restart.bin", "rb").read())
    except OSError as e: print(s, "missing", e); continue
    n = len(a) // 4; out = []
    for f in range(4):
        x = a[f*n:(f+1)*n]; y = b[f*n:(f+1)*n]
        md = max(abs(p - q) for p, q in zip(x, y)); mx = max(abs(p) for p in x) or 1.0
        out.append(f"f{f} {md / mx:.2e}")
    print(f"{s}: recip vs default, max|diff|/max|value| per field: " + ", ".join(out))
PY
