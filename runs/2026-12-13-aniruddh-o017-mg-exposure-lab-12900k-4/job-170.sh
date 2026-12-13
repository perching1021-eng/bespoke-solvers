#!/usr/bin/env bash
# O-017 v8: multigrid latency exposure on lab-4 (the v8 calibration machine), plus the FFT pair interleaved (job 168's 0.843 was
# sequential). Binary = job 166's perf build (candidate a43b709; solvers/ tree = main 665ced3). See expo-body.inc.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
M=aniruddh-lab-12900k-4; O=results/mgexpo-m4; ROUNDS=5
W=$R/results/wt-a025; BIN=$R/results/build-perf-a025/channel395; GRID=$W/results/bench/perf-$M-m60x76x90-mgf2m/grids; WIS=$R/results/v8comm/wisdom/ours-stock-np4.txt
. $R/results/a025/jobs/expo-body.inc
mkdir -p $O; git -C $W log --oneline -1 | tee $O/commit.txt; cp $R/results/a025/jobs/expo-body.inc $R/results/a025/jobs/170-X-mgexpo-m4.sh $O/ 2>/dev/null
cd $W
waitidle || exit 3
k1=$(date -u +%FT%TZ)
for r in $(seq $ROUNDS); do o=$(( (r + 1) % 2 )); for c in fft mgs mgx; do cfg $c $r $o; done; done
k2=$(date -u +%FT%TZ); sleep 65
$R/results/queue/clocks.sh $k1 $k2 $R/$O/*/record
echo "end $(date -u +%FT%TZ)"
