#!/bin/zsh
# O-038: whole GRI runs of the branch, matrix of the chemistry in 32 and in 64 bits. Settings and snapshots of the scored runs, element totals on.
R=$REPO/results; P=$R/o038; T=$P/src/solvers/counterflow2d; G=$R/o033/gri; cd $P
for x in "f32 100 40 8" "f64 100 40 8" "f32 200 80 8" "f32 200 80 1" "f64 200 80 8"; do
  a=(${=x}); d=run/$a[1]-$a[2]-r$a[4]; [ -e $d/done ] && continue; mkdir -p $d
  mpirun --oversubscribe -np $a[4] $P/r-$a[1]/counterflow2d $T/config/one-reaction.ini $T/config/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI nx=$a[2] ny=$a[3] elements=1 report_every=1 out=$P/$d/out > $d/log 2>&1 < /dev/null && touch $d/done || echo "FAILED $d"
  echo "$d $(date +%H:%M) $(grep '^END' $d/log | cut -c1-300)"
done
echo WHOLE DONE
