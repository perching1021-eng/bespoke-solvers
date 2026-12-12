#!/usr/bin/env bash
# A-021 on aniruddh-lab-12900k: scorecard v3's timing series again with the vectorisable transfers (PR #82 merged as b02603a on main; solvers tree identical to the branch build 5ed565b,
# results/main-b026.bundle; includes #78's span-aware run.dims auto): build with warnings as errors, ctest, then ours with the accuracy run's
# keys (2 fixed V(2,1) cycles) at stock / x4 / x16 (60x76x90 per box), np 1,2,4 on P-cores, 5 repeats, run.dims auto, OURS_ONLY,
# VARIANT=mgf2t. Waits until the machine is idle.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a021v3; mkdir -p $O
git fetch -q -f results/main-b026.bundle aniruddh/main-b026:refs/bundles/a021b 2>&1 | tail -1
[ -d results/wt-a021b ] || git worktree add -q --detach results/wt-a021b refs/bundles/a021b
git -C results/wt-a021b checkout -q -f --detach refs/bundles/a021b && git -C results/wt-a021b log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-a021b; B=$R/results/build-a021b
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log | tail -6
for i in $(seq 40); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && break; sleep 30; done
echo "== perf start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
(cd $W && MESH=60x76x90 DIMS=auto OURS_ONLY=1 VARIANT=mgf2t BUILD=$R/results/build-perf-a021b \
  OURS_SET="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2" \
  bash bench/perf_channel395.sh aniruddh-lab-12900k "stock x4 x16") > $O/perf.txt 2>&1
echo "perf rc=$?"; tail -25 $O/perf.txt
P=$W/results/bench/perf-aniruddh-lab-12900k-m60x76x90-mgf2t
for f in $(ls -d $P/ours-*/runs/np*-t1-r0 2>/dev/null); do echo "$(basename $(dirname $(dirname $f))) $(basename $f): $(grep -h 'multigrid) auto' $f/log.txt | sed 's/.*INFO \] //' | cut -c1-200)"; done
echo "end $(date -u +%FT%TZ)"
