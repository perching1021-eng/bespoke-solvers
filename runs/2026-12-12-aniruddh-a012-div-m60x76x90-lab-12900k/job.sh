#!/usr/bin/env bash
# A-012 follow-ups from orch's #60 review (provisional until these pass):
#  (b) end-of-step divergence time series, max and volume-weighted rms, mg tol 1e-1 vs fft, over the full scorecard window
#      (60x76x90 from the o009 s1 restart, time.cfl 1, all, 18923 steps, stats.start 1183, every 12), logged every 50 steps.
#      mg: np 5 on cores 0-4, run.dims 1,5 (as a012-acc2's mg2-tol1e-1: expected bitwise the same end state, logging has no side effects);
#      fft: np 3 on cores 5-7, run.dims auto. Accuracy is evaluated too (eval.py, locally).
#  non-blocking: A-001's inviscid energy test with mg at tol 1e-1 and 1e-2 (test_m3 inviscid ... <mg_tol>, measurement only).
# Code: results/a012div.bundle, branch aniruddh/A-012-div-rms (main 884e9a5 + a1b4d63 rms|div| log column + cc12fde test_m3 mg mode).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a012-div; mkdir -p $O
git fetch -q -f results/a012div.bundle aniruddh/A-012-div-rms:refs/bundles/a012div 2>&1 | tail -1
[ -d results/wt-a012div ] || git worktree add -q --detach results/wt-a012div refs/bundles/a012div
git -C results/wt-a012div checkout -q -f --detach refs/bundles/a012div && git -C results/wt-a012div log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-a012div; B=$R/results/build-a012div
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
md5sum $R/results/o016/in/restart.bin > $O/in.md5
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed" $O/ctest.log | tail -2
echo "== inviscid mg $(date -u +%FT%TZ)"
(cd $W/solvers/channel395 && python3 tools/make_grid.py --nx 16 --ny 16 --nz 16 --ratio 10.7028 -o $O/grid_gr16.dat >/dev/null \
  && python3 tools/make_grid.py --nx 16 --ny 16 --nz 16 --ratio 1 -o $O/grid_uni16.dat >/dev/null)
for t in 1e-1 1e-2; do for gg in uni16 gr16; do
  OMP_NUM_THREADS=1 mpirun -n 4 --map-by pe-list=0,1,2,3:ordered $B/test_m3 inviscid $O/grid_$gg.dat 1,1,4 $t > $O/inv-$gg-mg$t-np4.txt 2>&1
  OMP_NUM_THREADS=1 mpirun -n 1 --map-by pe-list=0:ordered $B/test_m3 inviscid $O/grid_$gg.dat 1,1,1 $t > $O/inv-$gg-mg$t-np1.txt 2>&1
done; done
grep -h "MEASURE\|FAIL\|max|div|" $O/inv-*.txt | head -24
run() { # name np pe-list extra...
  local n=$1 np=$2 pe=$3; shift 3
  echo "== $n start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
  OMP_NUM_THREADS=1 mpirun -n $np --map-by pe-list=$pe:ordered --report-bindings $B/channel395 -grid $R/results/o016/in/grid-60x76x90.dat \
    --set time.cfl=1.0 "$@" \
    -init restart:$R/results/o016/in/restart.bin -steps 18923 -stats 1183 -every 12 -log 50 -save 100000000 -out $O/$n > $O/$n.stdout 2>&1
  echo "$n rc=$? $(cat $O/$n/restart.txt 2>/dev/null) $(date -u +%FT%TZ)"
}
k1=$(date -u +%FT%TZ)
run mg-tol1e-1 5 0,1,2,3,4 --set run.dims=1,5 --set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=1e-1 &
run fft 3 5,6,7 --set poisson.solver=fft &
wait
k2=$(date -u +%FT%TZ); sleep 65
mkdir -p $O/clocks; $R/results/queue/clocks.sh $k1 $k2 $O/clocks
echo "end $(date -u +%FT%TZ)"
