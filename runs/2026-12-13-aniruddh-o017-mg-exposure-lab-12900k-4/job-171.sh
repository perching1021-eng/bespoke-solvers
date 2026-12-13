#!/usr/bin/env bash
# O-017 v8: follow-up to job 170. At x16 the 20 us pair was below the run-to-run noise (injected 13 ms on a ~590 ms step, 2.2 %, while
# the base runs spread 5 %). Here: 100 us per message (~65 ms/step at x16, ~11 %), interleaved base/inj, 5 rounds, order flipped each
# round, at x16 and at stock (stock checks linearity against job 170's 20 us value, 1.14). Same binary and keys as 170.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
M=aniruddh-lab-12900k-4; O=results/mgexpo100-m4; ROUNDS=5
W=$R/results/wt-a025; BIN=$R/results/build-perf-a025/channel395; GRID=$W/results/bench/perf-$M-m60x76x90-mgf2m/grids; WIS=$R/results/v8comm/wisdom/ours-stock-np4.txt
. $R/results/a025/jobs/expo-body.inc
pair() {  # name grid steps round order
  local n=$1 g=$2 st=$3 r=$4 o=$5 a b inj t
  if [ $o = 0 ]; then a=0; b=100; else a=100; b=0; fi
  for inj in $a $b; do [ $inj = 0 ] && t=base || t=inj; one $n-$t-r$r $inj 1 $BIN $GRID/$g $st $MG; done; }
mkdir -p $O; git -C $W log --oneline -1 | tee $O/commit.txt; cp $R/results/a025/jobs/expo-body.inc $R/results/a025/jobs/171-X-mgexpo100-m4.sh $O/ 2>/dev/null
cd $W
waitidle || exit 3
k1=$(date -u +%FT%TZ)
for r in $(seq $ROUNDS); do o=$(( (r + 1) % 2 )); pair mgx100 ours-x16.dat 60 $r $o; pair mgs100 ours-stock.dat 205 $r $o; done
k2=$(date -u +%FT%TZ); sleep 65
$R/results/queue/clocks.sh $k1 $k2 $R/$O/*/record
echo "end $(date -u +%FT%TZ)"
