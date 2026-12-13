#!/usr/bin/env bash
# A-050 test fix (19090ea: m3-dprc-mg-4 on 2x1x2; 1x2x2 aborted in job 411 because the multigrid needs y whole). Untimed: build -Werror + full ctest only.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a050-ctest-m2; mkdir -p $O
git fetch -q -f results/a050b.bundle aniruddh/A-050-reciprocal-projection:refs/bundles/a050b 2>&1 | tail -n 1
[ -d results/wt-a050b ] || git worktree add -q --detach results/wt-a050b refs/bundles/a050b
git -C results/wt-a050b checkout -q -f --detach refs/bundles/a050b && git -C results/wt-a050b log --oneline -1 | cut -c1-100 | tee $O/commit.txt
case "$(git -C results/wt-a050b rev-parse HEAD)" in 19090ea*) ;; *) echo "wt-a050b is not at 19090ea"; exit 1 ;; esac
B=$R/results/build-a050b
cmake -S results/wt-a050b/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -n 20 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"
grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log
grep -h "^PASS\|^FAIL" $B/test-out/m3-dprc*.log 2>/dev/null | cut -c1-160
grep -E "m3-dprc" $O/ctest.log | cut -c1-160
