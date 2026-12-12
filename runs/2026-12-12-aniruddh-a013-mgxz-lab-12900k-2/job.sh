#!/usr/bin/env bash
# A-013: multigrid on px x 1 x pz grids (branch aniruddh/A-013-mg-xz 7885471, from results/a013.bundle).
# (1) build + full ctest; (2) tests/run_tests.sh mg (incl. m2-mgxz-4/6/8, m2-mg90xz-6) with output kept;
# (3) 300-step runs from the scorecard restart (60x76x90, time.cfl 1, all, mg tol 1e-1, guess zero), one rank per P-core
#     (--bind-to core --map-by core): np 6 on 1x1x6 / 2x1x3 / 3x1x2; np 8 on 4x1x2 (the only 8-rank mg grid); np 4 on 2x1x2;
#     FFT np 6 on auto for reference. Same physics, so the logs should agree to round-off growth; step times are per layout.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a013; mkdir -p $O; PIN="--bind-to core --map-by core"
git fetch -q -f results/a013.bundle aniruddh/A-013-mg-xz:refs/bundles/a013 2>&1 | tail -1
[ -d results/wt-a013 ] || git worktree add -q --detach results/wt-a013 refs/bundles/a013
git -C results/wt-a013 checkout -q -f --detach refs/bundles/a013 && git -C results/wt-a013 log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-a013; B=$R/results/build-a013
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed|Failed" $O/ctest.log | tail -5
cd $W/solvers/channel395
BIN=$B GRID=$B/case/grid.dat OUT_DIR=$O/out MPIRUN=mpirun MPIRUN_FLAGS="--map-by :OVERSUBSCRIBE" OMP_NUM_THREADS=1 bash tests/run_tests.sh mg
grep -h "^FAIL \|^PASS V\|^PASS multigrid conv\|^PASS comm\|^FAIL" $O/out/m2-mg*.log
G=$R/results/o016/in/grid-60x76x90.dat
waitidle
run() { # name np extra...
  local n=$1 np=$2; shift 2
  OMP_NUM_THREADS=1 mpirun -n $np $PIN $B/channel395 -grid $G --set time.cfl=1.0 -init restart:$R/results/o016/in/restart.bin \
    -steps 300 -warmup 20 -stats 1000000000 -log 50 -save 100000000 -out $O/$n "$@" > $O/$n.stdout 2>&1
  echo "$n rc=$? $(grep -m1 'process grid' $O/$n/log.txt | sed 's/.*INFO ] //' | cut -c1-80)"
}
MG="--set poisson.solver=mg --set poisson.mg_tol=1e-1"
run fft-np6 6
run mg-1x6 6 $MG --set run.dims=1,6
run mg-2x3 6 $MG --set run.px=2 --set run.dims=1,3
run mg-3x2 6 $MG --set run.px=3 --set run.dims=1,2
run mg-auto-np6 6 $MG
run mg-4x2 8 $MG --set run.px=4 --set run.dims=1,2
run mg-2x2 4 $MG --set run.px=2 --set run.dims=1,2
for n in fft-np6 mg-1x6 mg-2x3 mg-3x2 mg-auto-np6 mg-4x2 mg-2x2; do echo "== $n"; grep "INFO \]  *300 " $O/$n/log.txt | cut -c1-140; grep -m1 "time per step" $O/$n/log.txt | sed 's/.*INFO ] //' | cut -c1-90; done
echo "end $(date -u +%FT%TZ)"
