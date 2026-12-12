#!/usr/bin/env bash
# A-015 step c item d (bc9a659): run.dims auto for mg on the alpha/beta model + PoissonMG::levelCount; build with warnings as errors,
# full ctest; then print the mg and dxz/dlxz lines from ctest's own logs (the reference runs are in the same sequence there).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a015ab; mkdir -p $O
git fetch -q -f results/a015ab.bundle aniruddh/A-015-mg-agglomeration:refs/bundles/a015ab 2>&1 | tail -1
[ -d results/wt-a015ab ] || git worktree add -q --detach results/wt-a015ab refs/bundles/a015ab
git -C results/wt-a015ab checkout -q -f --detach refs/bundles/a015ab && git -C results/wt-a015ab log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-a015ab; B=$R/results/build-a015ab
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log | tail -6
for f in $(find $B/test-out -name "m2-mg*.log" -o -name "m3-dxz-*.log" -o -name "m4-dlxz-*.log" | sort); do echo "-- $(basename $f): $(grep -h "^FAIL\|factor\|layout independence\|same velocity\|ALL PASS\|levels" $f | cut -c1-220 | tr "\n" "|")"; done
echo "-- test_procgrid: $(grep -h "test_procgrid" $O/ctest.log | head -2 | tr "\n" " ")"
for beta in default 0; do
  extra=""; [ $beta = 0 ] && extra="--set run.grid_beta_s_per_byte=0"
  OMP_NUM_THREADS=1 mpirun -n 4 --map-by pe-list=0,1,2,3:ordered $B/channel395 -grid $R/results/o016/in/grid-60x76x90.dat --set poisson.solver=mg \
    --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 $extra -init laminar -steps 2 -log 1 -out $O/auto-$beta > $O/auto-$beta.stdout 2>&1
  echo "auto (beta $beta): rc=$? $(grep -h 'process grid' $O/auto-$beta/log.txt $O/auto-$beta.stdout 2>/dev/null | head -2 | tr '\n' ' ')"
done
echo "end $(date -u +%FT%TZ)"
