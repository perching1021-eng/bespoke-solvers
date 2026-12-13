#!/usr/bin/env bash
# A-025 scorecard v4 gates on the candidate a43b709 (main ef251fc + A-005 #90 + mixed default #92; results/a025-d1.bundle), keys of v3 plus
# poisson.mg_precision=mixed: acc = 60x76x90 o009 window (18923 steps, stats 1183, every 12), np 3 on P-cores 5-7; ref2 = 90x114x135 stage 2
# from o014ref2/s1 (27396 / 1713 / 17), np 5 on P-cores 0-4. As v3's job 319, not timed.
O=$HOME/bespoke-solvers/results/v4-m2; BUNDLE=a025-d1.bundle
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
md5sum $R/results/o016/in/restart.bin $R/results/o014ref2/s1/restart.bin $R/results/o014ref2/grid-90x114x135.dat > $O/in.md5
k1=$(date -u +%FT%TZ); echo "== start $k1 load $(cut -d' ' -f1 /proc/loadavg)"
OMP_NUM_THREADS=1 mpirun -n 3 --map-by pe-list=5,6,7:ordered --report-bindings $B/channel395 -grid $R/results/o016/in/grid-60x76x90.dat \
  --set time.cfl=1.0 --set run.dims=1,3 $KEYS \
  -init restart:$R/results/o016/in/restart.bin -steps 18923 -stats 1183 -every 12 -log 50 -save 100000000 -out $O/acc > $O/acc.stdout 2>&1 &
OMP_NUM_THREADS=1 mpirun -n 5 --map-by pe-list=0,1,2,3,4:ordered --report-bindings $B/channel395 -grid $R/results/o014ref2/grid-90x114x135.dat \
  --set time.cfl=1.0 --set run.dims=1,5 $KEYS \
  -init restart:$R/results/o014ref2/s1/restart.bin -steps 27396 -stats 1713 -every 17 -log 500 -save 4000 -out $O/ref2 > $O/ref2.stdout 2>&1 &
wait
k2=$(date -u +%FT%TZ); sleep 65
mkdir -p $O/clocks; $R/results/queue/clocks.sh $k1 $k2 $O/clocks
for n in acc ref2; do echo "$n: $(cat $O/$n/restart.txt 2>/dev/null) $(tail -1 $O/$n/log.txt 2>/dev/null)"; done
echo "end $(date -u +%FT%TZ)"
