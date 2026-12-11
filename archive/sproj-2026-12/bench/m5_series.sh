#!/usr/bin/env bash
# Milestone M5: the whole measurement series, one run at a time (nothing else may
# run meanwhile). Strong scaling of both codes on the 60k mesh and on the A2 mesh
# (x2.5 per direction, 0.93M cells); weak scaling at ~60k cells per rank; MPI call
# counts of pimpleFoam. pimpleFoam starts from developed turbulence (the baseline
# run at t = 4000, mapped); channel395's cost does not depend on the flow.
#   bash bench/m5_series.sh > results/m5_series.log 2>&1
#   PART=c395 or PART=foam runs only that code's half.
set -u
here=$(cd "$(dirname "$0")/.." && pwd)
cd "$here" || exit 1
step() { echo; echo "===== $* ($(date +%T))"; }
SRC=$here/cases/foam-baseline

PART=${PART:-all}
if [ "$PART" != foam ]; then
step "channel395 strong, 60k";   bash bench/run_c395.sh 1 "1 2 4" 200
step "channel395 strong, 60k, 8 cores (P+E)"; CORES=all bash bench/run_c395.sh 1 "8" 200
step "channel395 strong, 0.93M"; bash bench/run_c395.sh 2.5 "1 2 4" 40
step "channel395 strong, 0.93M, 8 cores"; CORES=all bash bench/run_c395.sh 2.5 "8" 40
for P_f in "2 1.26" "4 1.5874" "8 2"; do
  read -r P f <<<"$P_f"
  c=p; [ "$P" -gt 4 ] && c=all
  step "channel395 weak, $P ranks, f $f"; CORES=$c TAG=weak bash bench/run_c395.sh "$f" "$P" 100
done
fi
[ "$PART" = c395 ] && { step "all done"; exit 0; }

for f in 1 2.5; do
  step "pimpleFoam setup f $f"; SOURCE=$SRC bash bench/setup_case.sh "$f" 60 || exit 1
  step "pimpleFoam strong f $f";  bash bench/run_strong.sh "cases/channel-f$f-dev" "1 2 4"
  step "pimpleFoam strong f $f, 8 cores"; CORES=all bash bench/run_strong.sh "cases/channel-f$f-dev" "8"
done
for P_f in "2 1.26" "4 1.5874" "8 2"; do
  read -r P f <<<"$P_f"
  c=p; [ "$P" -gt 4 ] && c=all
  step "pimpleFoam weak setup f $f"; SOURCE=$SRC bash bench/setup_case.sh "$f" 60 || exit 1
  step "pimpleFoam weak, $P ranks, f $f"; CORES=$c bash bench/run_strong.sh "cases/channel-f$f-dev" "$P"
done
step "pimpleFoam MPI counts, 60k, 4 ranks"
REPEATS=1 PRELOAD=$here/bench/mpicount/libmpicount.so bash bench/run_strong.sh cases/channel-f1-dev "4"
step "all done"
