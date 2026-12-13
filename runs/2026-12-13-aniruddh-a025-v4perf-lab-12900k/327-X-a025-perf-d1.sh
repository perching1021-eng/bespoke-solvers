#!/usr/bin/env bash
# A-025 scorecard v4 timing on aniruddh-lab-12900k: the candidate a43b709 (results/a025-d1.bundle), ours with the gate keys (2 fixed V(2,1)
# cycles, mixed) at stock / x4 / x16 (60x76x90 per box), np 1,2,4 on P-cores, 5 repeats, run.dims auto, OURS_ONLY, VARIANT=mgf2m. As v3's job 325.
O=$HOME/bespoke-solvers/results/a025perf; BUNDLE=a025-d1.bundle
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
git fetch -q -f results/$BUNDLE aniruddh/A-025-v4-candidate:refs/bundles/a025 2>&1 | tail -1
[ -d results/wt-a025 ] || git worktree add -q --detach results/wt-a025 refs/bundles/a025
git -C results/wt-a025 checkout -q -f --detach refs/bundles/a025 && git -C results/wt-a025 log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-a025; B=$R/results/build-a025
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log | tail -4
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
for i in $(seq 40); do python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)" && break; sleep 30; done
echo "== perf start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
(cd $W && MESH=60x76x90 DIMS=auto OURS_ONLY=1 VARIANT=mgf2m BUILD=$R/results/build-perf-a025 OURS_SET="$KEYS" \
  bash bench/perf_channel395.sh aniruddh-lab-12900k "stock x4 x16") > $O/perf.txt 2>&1
echo "perf rc=$?"; tail -25 $O/perf.txt
P=$W/results/bench/perf-aniruddh-lab-12900k-m60x76x90-mgf2m
for f in $(ls -d $P/ours-*/runs/np*-t1-r0 2>/dev/null); do echo "$(basename $(dirname $(dirname $f))) $(basename $f): $(grep -h 'multigrid) auto' $f/log.txt | sed 's/.*INFO \] //' | cut -c1-200)"; done
echo "end $(date -u +%FT%TZ)"
