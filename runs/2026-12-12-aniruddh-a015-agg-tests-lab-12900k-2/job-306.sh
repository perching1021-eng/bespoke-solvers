#!/usr/bin/env bash
# A-015: PoissonMG coarse-level agglomeration (hierarchy from the global counts, gather/scatter onto group leaders). Build the branch
# aniruddh/A-015-mg-agglomeration (results/a015.bundle; 9f5f3a6 + main merged) with warnings as errors, full ctest, then the
# multigrid tests (m2-mg*: levels, convergence factor, new check 3b = 2 fixed V/W cycles vs a 1-rank solve on MPI_COMM_SELF)
# and the mg layout tests (m3-dxz-*, m4-dlxz-*). Prints every m2-mg* log in full.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a015; mkdir -p $O
git fetch -q -f results/a015.bundle aniruddh/A-015-mg-agglomeration:refs/bundles/a015 2>&1 | tail -1
[ -d results/wt-a015 ] || git worktree add -q --detach results/wt-a015 refs/bundles/a015
git -C results/wt-a015 checkout -q -f --detach refs/bundles/a015 && git -C results/wt-a015 log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-a015; B=$R/results/build-a015
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log | tail -6
for f in mg dxz dlxz; do
  (cd $W/solvers/channel395 && BIN=$B GRID=$B/case/grid.dat OUT_DIR=$O/out MPIRUN=mpirun MPIRUN_FLAGS="--map-by :OVERSUBSCRIBE" OMP_NUM_THREADS=1 bash tests/run_tests.sh $f >> $O/tests.txt 2>&1)
done
cat $O/tests.txt
for f in $O/out/m2-mg*.log; do echo "==== $(basename $f)"; cat $f; done
echo "end $(date -u +%FT%TZ)"
