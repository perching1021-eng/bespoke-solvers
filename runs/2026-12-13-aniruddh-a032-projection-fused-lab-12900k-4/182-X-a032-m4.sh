#!/usr/bin/env bash
# A-032 on lab-4: branch aniruddh/A-032-projection-fused e7e6db4 (off main 4750e93); results/a032-m4.bundle. One binary:
#   T0 = poisson.projection_fused=false (= main), T1 = true (default).
# Build -Werror, ctest (restart_test.sh: fused == separate bitwise, fft / mg / mg+last, 1 and 4 ranks); identity (restart.bin after
# 100 steps from the scorecard restart) off vs on, 7 paths; timing T0/T1 interleaved x3 at x16 np 4 and np 1, x4 np 4, stock np 4
# (v5 grids, node alpha/beta), timers off. Pre-registered in A-032.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a032ab; mkdir -p $O; PIN="--bind-to core --map-by core"
git fetch -q -f results/a032-m4.bundle aniruddh/A-032-projection-fused:refs/bundles/a032 2>&1 | tail -1
[ -d results/wt-a032 ] || git worktree add -q --detach results/wt-a032 refs/bundles/a032
git -C results/wt-a032 checkout -q -f --detach refs/bundles/a032 && git -C results/wt-a032 log --oneline -1 | tee $O/commit.txt
B=$R/results/build-a032
cmake -S results/wt-a032/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log | tail -4
grep -h "projection-fused" $B/Testing/Temporary/LastTest.log | cut -c1-100
G=$R/results/o016/in/grid-60x76x90.dat; RS=$R/results/o016/in/restart.bin
GD=$R/results/wt-a029/results/bench/perf-aniruddh-lab-12900k-4-m60x76x90-mgf2m5/grids
md5sum $G $RS $GD/ours-*.dat > $O/in.md5
NODE="--set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
MG="--set poisson.solver=mg --set poisson.mg_guess=zero"
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
waitidle; echo "== identity $(date -u +%FT%TZ)"
idt() { local tag=$1 np=$2; shift 2
  for v in A B; do f=false; [ $v = B ] && f=true
    OMP_NUM_THREADS=1 mpirun -n $np $PIN $B/channel395 -grid $G --set time.cfl=1.0 --set run.dims=auto $NODE -init restart:$RS -steps 100 \
      -stats 1000000000 -log 50 -save 100 -out $O/id-$tag-$v --set poisson.projection_fused=$f "$@" > $O/id-$tag-$v.stdout 2>&1 || echo "id-$tag-$v rc=$?"; done
  cmp -s $O/id-$tag-A/restart.bin $O/id-$tag-B/restart.bin && echo "identity $tag: restart.bin IDENTICAL" || echo "identity $tag: restart.bin DIFFERS ($(cmp $O/id-$tag-A/restart.bin $O/id-$tag-B/restart.bin 2>&1 | head -1))"; }
idt fix2-mixed-n1 1 $MG --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2
idt fix2-mixed-n4 4 $MG --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2
idt fix2-double-n4 4 $MG --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=double
idt tol1e-2-mixed-n1 1 $MG --set poisson.mg_tol=1e-2
idt warm-fix2-mixed-n1 1 --set poisson.solver=mg --set poisson.mg_guess=previous --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2
idt fft-n4 4 --set poisson.solver=fft
idt last-fix2-mixed-n4 4 $MG --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set time.pressure_stages=last --set time.pressure_guess=previous
grep -h "Projection:" $O/id-fix2-mixed-n4-A.stdout $O/id-fix2-mixed-n4-B.stdout | head -2 | cut -c1-70
waitidle; echo "== timing $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
OP="$MG --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 $NODE"
cfg() { case $1 in T0) echo "--set poisson.projection_fused=false";; T1) echo "--set poisson.projection_fused=true";; esac; }
tim() { local n=$1 c=$2 np=$3 gr=$4 st=$5 wu=$6; shift 6
  OMP_NUM_THREADS=1 mpirun -n $np $PIN $B/channel395 -grid $gr -init laminar --set time.cfl=1.0 --set run.dims=auto $OP \
    $(cfg $c) -steps $st -warmup $wu -stats 1000000000 -log 1000000000 -save 1000000000 -out $O/$n "$@" > $O/$n.stdout 2>&1; echo "$n rc=$? $(date -u +%T)"; }
for r in 1 2 3; do for c in T0 T1; do
  tim x16-n4-$c-r$r $c 4 $GD/ours-x16.dat 60 10; tim x16-n1-$c-r$r $c 1 $GD/ours-x16.dat 40 5
  tim x4-n4-$c-r$r $c 4 $GD/ours-x4.dat 150 10; tim st-n4-$c-r$r $c 4 $GD/ours-stock.dat 400 20; done; done
echo "end $(date -u +%FT%TZ)"
