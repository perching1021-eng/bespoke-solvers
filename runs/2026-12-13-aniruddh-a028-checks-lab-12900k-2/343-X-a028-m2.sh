#!/usr/bin/env bash
# A-028 on lab-2: multigrid grid chooser (branch aniruddh/A-028-mg-grid-chooser; results/a028-m2.bundle). B = this build, A = main
# 4e7dab2 (same bundle). Build B -Werror, ctest (test_procgrid has the A-028 picks and the target-mesh table). Orch's requirement: the grid
# choice changes only the grid, so for a fixed grid A and B are bitwise identical (restart.bin cmp after 100 steps from the scorecard
# restart, 60x76x90, np 4, mg operating point) on 2x1x2 and 4x1x1; and B's run.dims auto equals B's explicit 2x1x2 there. Then the auto
# picks (log lines) at stock np 2/4/5, x4 np 2/4, x16 np 2/4 (3 steps each), default keys and with the one-node beta (target / 20).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a028id; mkdir -p $O; PIN="--bind-to core --map-by core"
git fetch -q -f results/a028-m2.bundle aniruddh/A-028-mg-grid-chooser:refs/bundles/a028 main:refs/bundles/a028main 2>&1 | tail -1
for v in a028 a028main; do
  [ -d results/wt-$v ] || git worktree add -q --detach results/wt-$v refs/bundles/$v
  git -C results/wt-$v checkout -q -f --detach refs/bundles/$v && git -C results/wt-$v log --oneline -1 | tee -a $O/commit.txt
done
BA=$R/results/build-a028main; BB=$R/results/build-a028
cmake -S results/wt-a028main/solvers/channel395 -B $BA -DCMAKE_BUILD_TYPE=Release > $O/buildA.log 2>&1 && cmake --build $BA -j 16 >> $O/buildA.log 2>&1 || { echo "A build failed"; tail -30 $O/buildA.log; exit 1; }
cmake -S results/wt-a028/solvers/channel395 -B $BB -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $BB -j 16 >> $O/build.log 2>&1 || { echo "B build failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $BB --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log | tail -4
grep -A30 "test_procgrid" $O/ctest.log | grep -E "target pick|FAIL|passed" | head -20
G=$R/results/o016/in/grid-60x76x90.dat; RS=$R/results/o016/in/restart.bin; GX4=$R/results/a028in/ours-x4.dat; GX=$R/results/a026in/ours-x16.dat
md5sum $G $RS $GX4 $GX > $O/in.md5
OP="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2"
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
waitidle; echo "== identity $(date -u +%FT%TZ)"
idr() { local tag=$1 bd=$2; shift 2
  OMP_NUM_THREADS=1 mpirun -n 4 $PIN $bd/channel395 -grid $G --set time.cfl=1.0 -init restart:$RS -steps 100 -stats 1000000000 -log 50 \
    -save 100 -out $O/id-$tag $OP "$@" > $O/id-$tag.stdout 2>&1 || echo "id-$tag rc=$?"
  grep -h "process grid" $O/id-$tag.stdout | head -2 | sed "s/^/  $tag: /"; }
cmpr() { cmp -s $O/id-$1/restart.bin $O/id-$2/restart.bin && echo "identity $1 vs $2: restart.bin IDENTICAL" || echo "identity $1 vs $2: restart.bin DIFFERS ($(cmp $O/id-$1/restart.bin $O/id-$2/restart.bin 2>&1 | head -1))"; }
idr A-22 $BA --set run.px=2 --set run.dims=1,2; idr B-22 $BB --set run.px=2 --set run.dims=1,2
idr A-41 $BA --set run.px=4 --set run.dims=1,1; idr B-41 $BB --set run.px=4 --set run.dims=1,1
idr B-auto $BB --set run.dims=auto
cmpr A-22 B-22; cmpr A-41 B-41; cmpr B-auto B-22
echo "== auto picks $(date -u +%FT%TZ)"
NODE=$(python3 -c "print(48 / 12.5e9 / 20)")
pk() { local tag=$1 np=$2 gr=$3; shift 3
  OMP_NUM_THREADS=1 mpirun -n $np $PIN $BB/channel395 -grid $gr -init laminar --set time.cfl=1.0 --set run.dims=auto $OP -steps 3 \
    -stats 1000000000 -log 1000000000 -save 1000000000 -out $O/pk-$tag "$@" > $O/pk-$tag.stdout 2>&1 || echo "pk-$tag rc=$?"
  echo "  $tag: $(grep -h 'process grid (multigrid) auto' $O/pk-$tag.stdout | head -1 | sed 's/.*auto: //')"; }
for net in target node; do
  EX=""; [ $net = node ] && EX="--set run.grid_beta_s_per_byte=$NODE"
  echo " network $net"
  pk st-n2-$net 2 $G $EX; pk st-n4-$net 4 $G $EX; pk st-n5-$net 5 $G $EX
  pk x4-n2-$net 2 $GX4 $EX; pk x4-n4-$net 4 $GX4 $EX; pk x16-n2-$net 2 $GX $EX; pk x16-n4-$net 4 $GX $EX
done
echo "end $(date -u +%FT%TZ)"
