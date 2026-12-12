#!/usr/bin/env bash
# A-014 scorecard v3 at 2 fixed V(2,1) cycles per solve (mg_tol 0, mg_max_cycles 2; see job 318) on the A-015 build (9ac6742, results/a015.bundle). Two accuracy runs together (not timed):
#  acc:  60x76x90 from the o009 s1 spin-up restart, the window of o009-ours-60x76x90-v1 / a012-acc2 (18923 steps, stats.start 1183, every 12),
#        np 3 (1x1x3) on P-cores 5-7;
#  ref2: 90x114x135 stage 2 from the v2 stage-1 restart (o014ref2/s1), v2's stage-2 steps / stats.start / every (27396 / 1713 / 17),
#        np 5 (1x1x5) on P-cores 0-4.
# time.cfl 1.0 and the same poisson keys in both (run.* may differ: spec allowed_config_keys).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/v3f2-m2; mkdir -p $O
git fetch -q -f results/a015.bundle aniruddh/A-015-mg-agglomeration:refs/bundles/a015 2>&1 | tail -1
[ -d results/wt-a015 ] || git worktree add -q --detach results/wt-a015 refs/bundles/a015
git -C results/wt-a015 checkout -q -f --detach refs/bundles/a015 && git -C results/wt-a015 log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-a015; B=$R/results/build-v3f2
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
md5sum $R/results/o016/in/restart.bin $R/results/o014ref2/s1/restart.bin $R/results/o014ref2/grid-90x114x135.dat > $O/in.md5
k1=$(date -u +%FT%TZ)
echo "== start $k1 load $(cut -d' ' -f1 /proc/loadavg)"
OMP_NUM_THREADS=1 mpirun -n 3 --map-by pe-list=5,6,7:ordered --report-bindings $B/channel395 -grid $R/results/o016/in/grid-60x76x90.dat \
  --set time.cfl=1.0 --set run.dims=1,3 --set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 \
  -init restart:$R/results/o016/in/restart.bin -steps 18923 -stats 1183 -every 12 -log 50 -save 100000000 -out $O/acc > $O/acc.stdout 2>&1 &
OMP_NUM_THREADS=1 mpirun -n 5 --map-by pe-list=0,1,2,3,4:ordered --report-bindings $B/channel395 -grid $R/results/o014ref2/grid-90x114x135.dat \
  --set time.cfl=1.0 --set run.dims=1,5 --set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 \
  -init restart:$R/results/o014ref2/s1/restart.bin -steps 27396 -stats 1713 -every 17 -log 500 -save 4000 -out $O/ref2 > $O/ref2.stdout 2>&1 &
wait
k2=$(date -u +%FT%TZ); sleep 65
mkdir -p $O/clocks; $R/results/queue/clocks.sh $k1 $k2 $O/clocks
for n in acc ref2; do echo "$n: $(cat $O/$n/restart.txt 2>/dev/null) $(tail -1 $O/$n/log.txt 2>/dev/null)"; done
echo "end $(date -u +%FT%TZ)"
