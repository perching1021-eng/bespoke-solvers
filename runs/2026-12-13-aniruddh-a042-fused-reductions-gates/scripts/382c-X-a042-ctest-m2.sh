#!/usr/bin/env bash
# A-042 at 6a9a057: full ctest, incl. the new restart_test block (restart exactness with the v7 multigrid keys, mixed precision,
# reductions_fused on and off, np 1 and 4: 20 == 10 + restart + 10, bitwise; orch's review). lab-2.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a042-ctest2-m2; mkdir -p $O
git fetch -q -f results/a042m.bundle aniruddh/A-042-fused-reductions:refs/bundles/a042m 2>&1 | tail -n 1
git -C results/wt-a042m checkout -q -f --detach refs/bundles/a042m && git -C results/wt-a042m log --oneline -1 | cut -c1-100 | tee $O/commit.txt
case "$(git -C results/wt-a042m rev-parse HEAD)" in 6a9a057*) ;; *) echo "wt-a042m is not at 6a9a057"; exit 1 ;; esac
B=results/build-a042m-vm
cmake -S results/wt-a042m/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 \
  && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -n 20 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"
grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log
grep -hE "^(PASS|FAIL) +(restart-|reductions-fused)" $O/ctest.log
echo "end $(date -u +%FT%TZ)"
