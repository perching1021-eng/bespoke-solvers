#!/bin/zsh
# indication only: whole GRI runs on a laptop, 200x80, 4 ranks, GCC 16, versions in turn. Not a timing record.
R=$REPO/results; P=$R/o038; T=$P/src/solvers/counterflow2d; G=$R/o033/gri; cd $P; mkdir -p lap
for r in 1 2 3; do for v in f64-2 f64-4 f64-8 f32-2 f32-4; do
  mpirun -np 4 $P/w-$v/counterflow2d $T/config/one-reaction.ini $T/config/gri.ini reactions=$G/reactionsGRI thermo=$G/thermo.compressibleGasGRI nx=200 ny=80 elements=0 out=none report_every=1000000 > lap/$v-$r.log 2>&1 < /dev/null
  echo "$r $v $(uptime | sed 's/.*averages: //') $(grep -oE 'wall [0-9.]+ s; slowest rank: chemistry [0-9.]+' lap/$v-$r.log) $(grep -oE 'idle lanes.*kernel [0-9.]+ s' lap/$v-$r.log)"; done; done; echo LAP DONE
