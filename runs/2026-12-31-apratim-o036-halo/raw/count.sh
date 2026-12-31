#!/bin/zsh
# messages and bytes per step below nothing but the MPI calls (bench/mpicount): GRI 100x40, chemistry not shared, difference of two run lengths
R=REPO; P=$R/results/o036; N=$R/solvers/counterflow2d/config; G=$R/results/o033/gri
typeset -A X; X=(old $P/build-count-old/counterflow2d new $P/build-count-new/counterflow2d)
for g in "4 1" "2 2" "4 2" "2 4"; do a=(${=g}); for w in old new; do for t in 0.002 0.006; do
  d=$P/count/$a[1]x$a[2]/$w-$t; mkdir -p $d
  mpirun --oversubscribe -np $((a[1]*a[2])) -x MPICOUNT_DIR=$d $X[$w] $N/one-reaction.ini $N/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI nx=100 ny=40 px=$a[1] py=$a[2] balance=0 scalar_cache=0 snapshots=$t report_every=1 > $d/log 2>&1 < /dev/null || echo "FAILED $d $(tail -1 $d/log)"
done; done; done; echo COUNT DONE
