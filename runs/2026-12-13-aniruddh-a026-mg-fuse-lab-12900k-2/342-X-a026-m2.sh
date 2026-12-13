#!/usr/bin/env bash
# A-026 on lab-2 (moved from lab-4 169): mixed multigrid outer-loop fusion (branch aniruddh/A-026-mg-mixed-fuse, 7da2b77; results/a026-d1.bundle). B = this build;
# A = results/build-a025 (candidate a43b709, solvers/ tree identical to main 665ced3). Build -Werror, ctest; identity (restart.bin cmp after
# 100 steps from the scorecard restart, 60x76x90) on every mixed path + FP64 control; timing A/B interleaved x3: x16 np 4 and np 1,
# stock np 5 (60 / 60 / 300 steps from laminar, 10 / 10 / 20 warm-up), the ADR-0009 operating point (mixed default), timers off; then
# one A and one B x16 np 4 run with poisson.mg_timers for the kernel split.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a026ab; mkdir -p $O; PIN="--bind-to core --map-by core"
git fetch -q -f results/a026-d1.bundle aniruddh/A-026-mg-mixed-fuse:refs/bundles/a026 2>&1 | tail -1
[ -d results/wt-a026 ] || git worktree add -q --detach results/wt-a026 refs/bundles/a026
git -C results/wt-a026 checkout -q -f --detach refs/bundles/a026 && git -C results/wt-a026 log --oneline -1 | tee $O/commit.txt
BA=$R/results/build-a025; BB=$R/results/build-a026
[ -x $BA/channel395 ] || { echo "A build missing"; exit 1; }
cmake -S results/wt-a026/solvers/channel395 -B $BB -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $BB -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $BB --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log | tail -4
G=$R/results/o016/in/grid-60x76x90.dat; RS=$R/results/o016/in/restart.bin
GX=$R/results/a026in/ours-x16.dat
md5sum $G $RS $GX > $O/in.md5
MG="--set poisson.solver=mg --set poisson.mg_guess=zero"
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
waitidle; echo "== identity $(date -u +%FT%TZ)"
idt() { local tag=$1 np=$2; shift 2
  for v in A B; do bd=$BA; [ $v = B ] && bd=$BB
    OMP_NUM_THREADS=1 mpirun -n $np $PIN $bd/channel395 -grid $G --set time.cfl=1.0 --set run.dims=auto -init restart:$RS -steps 100 \
      -stats 1000000000 -log 50 -save 100 -out $O/id-$tag-$v "$@" > $O/id-$tag-$v.stdout 2>&1 || echo "id-$tag-$v rc=$?"; done
  cmp -s $O/id-$tag-A/restart.bin $O/id-$tag-B/restart.bin && echo "identity $tag: restart.bin IDENTICAL" || echo "identity $tag: restart.bin DIFFERS ($(cmp $O/id-$tag-A/restart.bin $O/id-$tag-B/restart.bin 2>&1 | head -1))"; }
idt fix2-mixed-n1 1 $MG --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2
idt fix2-mixed-n4 4 $MG --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2
idt fix1-mixed-n1 1 $MG --set poisson.mg_tol=0 --set poisson.mg_max_cycles=1
idt tol1e-2-mixed-n1 1 $MG --set poisson.mg_tol=1e-2
idt warm-fix2-mixed-n1 1 --set poisson.solver=mg --set poisson.mg_guess=previous --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2
idt fix2-double-n4 4 $MG --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=double
waitidle; echo "== timing $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
OP="$MG --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2"
tim() { local n=$1 bd=$2 np=$3 gr=$4 st=$5 wu=$6; shift 6
  OMP_NUM_THREADS=1 mpirun -n $np $PIN $bd/channel395 -grid $gr -init laminar --set time.cfl=1.0 --set run.dims=auto $OP \
    -steps $st -warmup $wu -stats 1000000000 -log 1000000000 -save 1000000000 -out $O/$n "$@" > $O/$n.stdout 2>&1; echo "$n rc=$? $(date -u +%T)"; }
for r in 1 2 3; do for v in A B; do bd=$BA; [ $v = B ] && bd=$BB
  tim x16-n4-$v-r$r $bd 4 $GX 60 10; tim x16-n1-$v-r$r $bd 1 $GX 60 10; tim st-n5-$v-r$r $bd 5 $G 300 20; done; done
for v in A B; do bd=$BA; [ $v = B ] && bd=$BB; tim k-x16-n4-$v $bd 4 $GX 60 10 --set poisson.mg_timers=true; done
echo "end $(date -u +%FT%TZ)"
