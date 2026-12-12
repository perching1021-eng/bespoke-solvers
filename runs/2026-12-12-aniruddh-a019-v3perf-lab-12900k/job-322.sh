#!/usr/bin/env bash
# A-019 on d1 (the machine with pimpleFoam's v2 timing; span-aware run.dims auto for mg, f904bed on aniruddh/A-015-mg-autodims = PR #74, results/a019.bundle): build with warnings as errors,
# ctest; then scorecard v3's timing series again with the new auto grids: ours with the accuracy run's keys (2 fixed V(2,1) cycles) at stock /
# x4 / x16 (60x76x90 per box), np 1,2,4 on P-cores, 5 repeats, run.dims auto, OURS_ONLY. Waits until the machine is idle.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a019; mkdir -p $O
git fetch -q -f results/a019.bundle aniruddh/A-015-mg-autodims:refs/bundles/a019 2>&1 | tail -1
[ -d results/wt-a019 ] || git worktree add -q --detach results/wt-a019 refs/bundles/a019
git -C results/wt-a019 checkout -q -f --detach refs/bundles/a019 && git -C results/wt-a019 log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-a019; B=$R/results/build-a019
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log | tail -6
for i in $(seq 40); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && break; sleep 30; done
echo "== perf start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
(cd $W && MESH=60x76x90 DIMS=auto OURS_ONLY=1 VARIANT=mgf2s BUILD=$R/results/build-perf-a019 \
  OURS_SET="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2" \
  bash bench/perf_channel395.sh aniruddh-lab-12900k "stock x4 x16") > $O/perf.txt 2>&1
echo "perf rc=$?"; tail -25 $O/perf.txt
P=$W/results/bench/perf-aniruddh-lab-12900k-m60x76x90-mgf2s
for f in $(ls -d $P/ours-*/runs/np*-t1-r0 2>/dev/null); do echo "$(basename $(dirname $(dirname $f))) $(basename $f): $(grep -h 'multigrid) auto\|Poisson: multigrid' $f/log.txt | sed 's/.*INFO \] //' | cut -c1-230 | tr '\n' '|')"; done
echo "end $(date -u +%FT%TZ)"
