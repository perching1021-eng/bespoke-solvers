#!/usr/bin/env bash
# A-063 (batch C, PR #196): re-bless the v9 and v9-restart golden snapshots --because a063-regate-v9keys-lab-12900k-4 (all three gates
# PASS on main's score.py). C1a changes dt, so these two snapshots move; the default case passes unchanged. Build build-a063g-6d0fe968
# (its tree is identical to #196's head 255c81d9, a no-op merge of main). Then the full golden test (np 1 and np 4, all three cases)
# and the full ctest. Env: exactly ctest's solver_golden environment (CTestTestfile.cmake). ~2 min, 4 cores at most.
C=6d0fe968
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
W=$R/results/wt-a063g; B=$R/results/build-a063g-$C; O=$R/results/a063golden
mkdir -p $O
git -C $W checkout -q -f --detach $C && git -C $W log --oneline -1 | cut -c1-100
[ "$(git -C $W rev-parse --short=8 HEAD)" = "$C" ] || { echo "wt-a063g is not at $C"; exit 1; }
[ -x $B/channel395 ] || { echo "no build at $B"; exit 1; }
export BIN=$B GRID=$B/case/grid.dat OUT_DIR=$B/test-out MPIRUN=$R/results/deps/prefix/bin/mpiexec MPIRUN_FLAGS="--map-by :OVERSUBSCRIBE" OMP_NUM_THREADS=1
cd $W/solvers/channel395
for c in v9 v9-restart; do python3 tests/golden_test.py --bless --because a063-regate-v9keys-lab-12900k-4 --case $c || { echo "bless $c failed"; exit 1; }; done
head -c 160 tests/golden/profile-40x50x30-v9.csv; echo
python3 tests/golden_test.py --report; echo "golden (np 1 + np 4, 3 cases) rc=$?"
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed|Failed" $O/ctest.log
cp tests/golden/profile-40x50x30-v9.csv tests/golden/profile-40x50x30-v9-restart.csv $O/
git -C $W status --short
md5sum $O/*.csv
