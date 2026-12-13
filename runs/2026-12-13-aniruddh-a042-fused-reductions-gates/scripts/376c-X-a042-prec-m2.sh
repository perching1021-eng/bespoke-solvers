#!/usr/bin/env bash
# A-042 diagnosis of restart_test's reductions-fused FAIL (job 376: max |diff| 6e-12 / 2.4e-11 > 1e-12 after 12 steps). Hypothesis: the
# rounding-level bulk change flips FP32 roundings in the mixed multigrid's cycles. Test: the same 3 cases with poisson.mg_precision double
# (expect ~1e-15) and mixed (expect job 376's values); max |field| for scale, per field (u, v, w, p). Build of job 376 (c6def95). lab-2.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a042-prec-m2; mkdir -p $O
B=$R/results/build-a042; git -C results/wt-a042 log --oneline -1 | cut -c1-80
G=$B/case/grid.dat; [ -f $G ] || { echo "no $G"; exit 1; }
for prec in double mixed; do for c in 1:mg 4:mg 4:mg-last; do IFS=: read -r n sv <<< "$c"
  d=$O/$prec-np$n-$sv; mkdir -p $d
  extra=(--set poisson.solver=mg --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=$prec)
  [[ "$sv" == *last ]] && extra+=(--set time.pressure_stages=last --set time.pressure_guess=previous)
  for v in true false; do
    mpirun -n $n --map-by :OVERSUBSCRIBE $B/channel395 -grid $G -steps 12 -save 12 -stats 1000 -log 12 -out $d/$v -init laminar "${extra[@]}" \
      --set poisson.reductions_fused=$v > $d/$v.stdout 2>&1 || echo "run $prec $c $v rc=$?"
  done
  python3 - $d/true $d/false "$prec np $n $sv" <<'ENDPY'
import sys
from array import array
a, b = array("d"), array("d")
a.frombytes(open(sys.argv[1] + "/restart.bin", "rb").read()); b.frombytes(open(sys.argv[2] + "/restart.bin", "rb").read())
n = len(a) // 4
out = []
for f, name in enumerate("uvwp"):
    x, y = a[f*n:(f+1)*n], b[f*n:(f+1)*n]
    out.append(f"{name}: diff {max(abs(p - q) for p, q in zip(x, y)):.1e} of max {max(abs(p) for p in y):.2g}")
print(f"{sys.argv[3]:22s} " + " | ".join(out))
ENDPY
done; done
echo "end $(date -u +%FT%TZ)"
