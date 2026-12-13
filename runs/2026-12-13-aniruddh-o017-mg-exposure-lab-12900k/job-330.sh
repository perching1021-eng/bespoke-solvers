#!/usr/bin/env bash
# Resubmit of 329 (it failed: libmpicount.so was not built in wt-a025 on d1). O-017 v8: multigrid latency exposure on d1 (cross-machine check of lab-4's job 170), and the FFT gap's cause: v2's own binary (434e608,
# job 140's) and the a43b709 perf build, interleaved, plus a replay of job 140's sequential order (base x3, then inj x3) with v2's binary.
# Reading: both FFT builds ~0.84 interleaved -> v2's 1.596 was the order/drift; v2 binary high and a43b709 low -> the build; both high
# on d1 and low on lab-4 -> the machine. See expo-body.inc.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
M=aniruddh-lab-12900k; O=results/mgexpo-d1; ROUNDS=5
W=$R/results/wt-a025; BIN=$R/results/build-perf-a025/channel395; GRID=$W/results/bench/perf-$M-m60x76x90-mgf2m/grids
V2=$R/results/wt-main; BIN2=$V2/results/build-perf-aniruddh-lab-12900k/channel395; GRID2=$V2/results/bench/perf-$M-m60x76x90/grids
WIS2=$GRID2/../wisdom/ours-stock-np4.txt; WIS=$WIS2
. $R/results/a025/jobs/expo-body.inc
mkdir -p $O; { git -C $W log --oneline -1; git -C $V2 log --oneline -1; } | tee $O/commit.txt; cp $R/results/a025/jobs/expo-body.inc $R/results/a025/jobs/330-X-mgexpo-d1.sh $O/ 2>/dev/null
make -C $W/bench/mpicount > $R/$O/mpicount-build.log 2>&1 || { echo "mpicount build failed"; exit 1; }
cd $W
waitidle || exit 3
k1=$(date -u +%FT%TZ)
one fftv2-seq-base 0 3 $BIN2 $GRID2/ours-stock.dat 205 --set run.dims=mpi --set poisson.fftw_plan=measure --set poisson.fftw_wisdom=$WIS2
one fftv2-seq-inj 20 3 $BIN2 $GRID2/ours-stock.dat 205 --set run.dims=mpi --set poisson.fftw_plan=measure --set poisson.fftw_wisdom=$WIS2
for r in $(seq $ROUNDS); do o=$(( (r + 1) % 2 )); for c in fft fftv2 mgs mgx; do cfg $c $r $o; done; done
k2=$(date -u +%FT%TZ); sleep 65
$R/results/queue/clocks.sh $k1 $k2 $R/$O/*/record
echo "end $(date -u +%FT%TZ)"
