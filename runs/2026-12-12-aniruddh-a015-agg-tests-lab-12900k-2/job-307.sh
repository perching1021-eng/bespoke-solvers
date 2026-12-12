#!/usr/bin/env bash
# A-015 confirmation after the tighter thresholds (0ab9151: factor < 0.2, mg layouts vs FFT to 1e-10): build with warnings as errors,
# full ctest; then print the mg and dxz/dlxz lines from ctest's own logs (the reference runs are in the same sequence there).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a015c; mkdir -p $O
git fetch -q -f results/a015.bundle aniruddh/A-015-mg-agglomeration:refs/bundles/a015 2>&1 | tail -1
[ -d results/wt-a015 ] || git worktree add -q --detach results/wt-a015 refs/bundles/a015
git -C results/wt-a015 checkout -q -f --detach refs/bundles/a015 && git -C results/wt-a015 log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-a015; B=$R/results/build-a015
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log | tail -6
for f in $(find $B/test-out -name "m2-mg*.log" -o -name "m3-dxz-*.log" -o -name "m4-dlxz-*.log" | sort); do echo "-- $(basename $f): $(grep -h "^FAIL\|factor\|layout independence\|same velocity\|ALL PASS\|levels" $f | cut -c1-220 | tr "\n" "|")"; done
echo "end $(date -u +%FT%TZ)"
