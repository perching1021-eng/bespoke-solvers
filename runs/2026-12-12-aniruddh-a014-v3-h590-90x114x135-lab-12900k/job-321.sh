#!/usr/bin/env bash
# A-014 scorecard v3 at 2 fixed V(2,1) cycles per solve (mg_tol 0, mg_max_cycles 2; see job 318) on the A-015 build (9ac6742, results/a015.bundle): the 590 hold-out stage 2 from the v2 spin-up restart
# (o014h590/s1), v2's stage-2 steps / stats.start / every (35020 / 3184 / 32), case.Ubulk 0.21907, time.cfl 1.0, np 5 (1x1x5) on P-cores 0-4.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/v3f2-h590; mkdir -p $O
git fetch -q -f results/a015.bundle aniruddh/A-015-mg-agglomeration:refs/bundles/a015 2>&1 | tail -1
[ -d results/wt-a015 ] || git worktree add -q --detach results/wt-a015 refs/bundles/a015
git -C results/wt-a015 checkout -q -f --detach refs/bundles/a015 && git -C results/wt-a015 log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-a015; B=$R/results/build-v3f2
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
md5sum $R/results/o014h590/s1/restart.bin $R/results/o014h590/grid-590-g60.dat > $O/in.md5
k1=$(date -u +%FT%TZ)
echo "== s2 start $k1 load $(cut -d' ' -f1 /proc/loadavg)"
OMP_NUM_THREADS=1 mpirun -n 5 --map-by pe-list=0,1,2,3,4:ordered --report-bindings $B/channel395 -grid $R/results/o014h590/grid-590-g60.dat \
  --set time.cfl=1.0 --set run.dims=1,5 --set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set case.Ubulk=0.21907 \
  -init restart:$R/results/o014h590/s1/restart.bin -steps 35020 -stats 3184 -every 32 -log 500 -save 4000 -out $O/s2 > $O/s2.stdout 2>&1
echo "s2 rc=$? $(cat $O/s2/restart.txt 2>/dev/null) $(date -u +%FT%TZ)"
k2=$(date -u +%FT%TZ); sleep 65
mkdir -p $O/clocks; $R/results/queue/clocks.sh $k1 $k2 $O/clocks
echo "end $(date -u +%FT%TZ)"
