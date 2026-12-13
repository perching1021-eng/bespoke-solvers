#!/usr/bin/env bash
# A-025 scorecard v4 590 hold-out on the candidate a43b709 (results/a025-d1.bundle): stage 2 from o014h590/s1, v2's 35020 / 3184 / 32,
# case.Ubulk 0.21907, time.cfl 1.0, np 5 (1x1x5) on P-cores 0-4, gate keys incl. mixed. As v3's job 321. After 327 (timing).
O=$HOME/bespoke-solvers/results/v4-h590; BUNDLE=a025-d1.bundle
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
md5sum $R/results/o014h590/s1/restart.bin $R/results/o014h590/grid-590-g60.dat > $O/in.md5
k1=$(date -u +%FT%TZ); echo "== s2 start $k1 load $(cut -d' ' -f1 /proc/loadavg)"
OMP_NUM_THREADS=1 mpirun -n 5 --map-by pe-list=0,1,2,3,4:ordered --report-bindings $B/channel395 -grid $R/results/o014h590/grid-590-g60.dat \
  --set time.cfl=1.0 --set run.dims=1,5 $KEYS --set case.Ubulk=0.21907 \
  -init restart:$R/results/o014h590/s1/restart.bin -steps 35020 -stats 3184 -every 32 -log 500 -save 4000 -out $O/s2 > $O/s2.stdout 2>&1
echo "s2 rc=$? $(cat $O/s2/restart.txt 2>/dev/null) $(date -u +%FT%TZ)"
k2=$(date -u +%FT%TZ); sleep 65
mkdir -p $O/clocks; $R/results/queue/clocks.sh $k1 $k2 $O/clocks
echo "end $(date -u +%FT%TZ)"
