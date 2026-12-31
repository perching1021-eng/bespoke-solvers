#!/bin/zsh
# old = 98d87707 (#267), new = halo branch, both with 17 digits in the output: every output file and the step lines without times
R=REPO; P=$R/results/o036; N=$R/solvers/counterflow2d/config; C=$R/cases/counterflow2d/openfoam/spec/counterFlowFlame2D/constant; G=$R/results/o033/gri
typeset -A X; X=(old $R/results/o033/bits/b-new/counterflow2d new $P/bits/b-new/counterflow2d)
one=($N/one-reaction.ini reactions=$C/reactions thermo=$C/thermo.compressibleGas); gri=($N/one-reaction.ini $N/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI)
go() { # label px py settings...
  local l=$1 a=$2 b=$3; shift 3; local d=$P/bits/cmp/$l-${a}x$b w
  for w in old new; do mkdir -p $d/$w; mpirun --oversubscribe -np $((a*b)) $X[$w] $@ px=$a py=$b out=$d/$w/out report_every=1 > $d/$w/log 2>&1 < /dev/null || echo "FAILED $l $w ${a}x$b: $(tail -1 $d/$w/log | cut -c1-150)"; done
  local f=$(diff -rq $d/old/out $d/new/out > /dev/null && echo same || echo DIFFERENT) s=$(diff <(grep ' its ' $d/old/log | sed 's/ chem .*//') <(grep ' its ' $d/new/log | sed 's/ chem .*//') > /dev/null && echo same || echo DIFFERENT)
  echo "$l on ${a}x$b: $(find $d/new/out -type f | wc -l | tr -d ' ') files $f; $(grep -c ' its ' $d/new/log) step lines $s"
}
for g in "1 1" "2 1" "1 2" "4 1" "2 2" "1 4" "6 1" "3 2" "2 3" "1 6" "8 1" "4 2" "2 4" "1 8"; do a=(${=g})
  go one-100x40 $a $one nx=100 ny=40 snapshots=0.02
  go one-37x26 $a $one nx=37 ny=26 snapshots=0.1
done
for g in "1 1" "2 2" "3 2" "4 2" "2 4" "8 1" "1 8"; do go gri-100x40 ${=g} $gri nx=100 ny=40 snapshots=0.005; done
go gri-100x40-groups 4 2 $gri nx=100 ny=40 snapshots=0.005 scalar_cache=20
go gri-100x40-elements 4 2 $gri nx=100 ny=40 snapshots=0.005 elements=1
go gri-100x40-long 4 2 $gri nx=100 ny=40 snapshots=0.1
go gri-100x40-long 2 2 $gri nx=100 ny=40 snapshots=0.1
echo CMP DONE
