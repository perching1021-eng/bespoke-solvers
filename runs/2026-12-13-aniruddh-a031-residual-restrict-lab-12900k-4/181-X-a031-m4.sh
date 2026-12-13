#!/usr/bin/env bash
# A-031 (+ A-030 final) on lab-4: branch aniruddh/A-031-mg-residual-restrict 4da6f39 (on A-030 38879d7: fused sweeps above
# poisson.mg_fuse_min_bytes, default 4 MiB per rank); results/a031-m4.bundle. One binary, three configurations:
#   T0 = both fusions off (= main), T1 = A-030 default + restriction two-pass, T2 = both at their defaults.
# Build -Werror, ctest (test_mg: both bitwise checks); identity (restart.bin after 100 steps from the scorecard restart) of
# mg_restrict_fused off vs on on 5 paths, plus all-off vs defaults at np 4; timing T0/T1/T2 interleaved x3 at x16 np 4 and np 1, x4 np 4,
# stock np 4 (v5 grids, node alpha/beta), timers off; kernel splits T1/T2 at x16 np 4 and stock np 4. Pre-registered in A-031.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a031ab; mkdir -p $O; PIN="--bind-to core --map-by core"
git fetch -q -f results/a031-m4.bundle aniruddh/A-031-mg-residual-restrict:refs/bundles/a031 2>&1 | tail -1
[ -d results/wt-a031 ] || git worktree add -q --detach results/wt-a031 refs/bundles/a031
git -C results/wt-a031 checkout -q -f --detach refs/bundles/a031 && git -C results/wt-a031 log --oneline -1 | tee $O/commit.txt
B=$R/results/build-a031
cmake -S results/wt-a031/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log | tail -4
grep -rh "fused smoothing\|fused residual-restriction" $B/test-out 2>/dev/null | cut -c1-80 | sort | uniq -c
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
      -stats 1000000000 -log 50 -save 100 -out $O/id-$tag-$v --set poisson.mg_restrict_fused=$f "$@" > $O/id-$tag-$v.stdout 2>&1 || echo "id-$tag-$v rc=$?"; done
  cmp -s $O/id-$tag-A/restart.bin $O/id-$tag-B/restart.bin && echo "identity $tag: restart.bin IDENTICAL" || echo "identity $tag: restart.bin DIFFERS ($(cmp $O/id-$tag-A/restart.bin $O/id-$tag-B/restart.bin 2>&1 | head -1))"; }
idt fix2-mixed-n1 1 $MG --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2
idt fix2-mixed-n4 4 $MG --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2
idt fix2-double-n4 4 $MG --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=double
idt tol1e-2-mixed-n1 1 $MG --set poisson.mg_tol=1e-2
idt warm-fix2-mixed-n1 1 --set poisson.solver=mg --set poisson.mg_guess=previous --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2
grep -h "restriction" $O/id-fix2-mixed-n4-A.stdout $O/id-fix2-mixed-n4-B.stdout | head -2 | cut -c1-60
for v in A B; do x="--set poisson.mg_smooth_fused=false --set poisson.mg_restrict_fused=false"; [ $v = B ] && x=""
  OMP_NUM_THREADS=1 mpirun -n 4 $PIN $B/channel395 -grid $G --set time.cfl=1.0 --set run.dims=auto $NODE -init restart:$RS -steps 100 \
    -stats 1000000000 -log 50 -save 100 -out $O/id-alloff-n4-$v $MG --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 $x > $O/id-alloff-n4-$v.stdout 2>&1 || echo "id-alloff-$v rc=$?"; done
cmp -s $O/id-alloff-n4-A/restart.bin $O/id-alloff-n4-B/restart.bin && echo "identity alloff-vs-default-n4: restart.bin IDENTICAL" || echo "identity alloff-vs-default-n4: DIFFERS"
waitidle; echo "== timing $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
OP="$MG --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 $NODE"
cfg() { case $1 in T0) echo "--set poisson.mg_smooth_fused=false --set poisson.mg_restrict_fused=false";; T1) echo "--set poisson.mg_restrict_fused=false";; T2) echo "--set poisson.mg_restrict_fused=true";; esac; }
tim() { local n=$1 c=$2 np=$3 gr=$4 st=$5 wu=$6; shift 6
  OMP_NUM_THREADS=1 mpirun -n $np $PIN $B/channel395 -grid $gr -init laminar --set time.cfl=1.0 --set run.dims=auto $OP \
    $(cfg $c) -steps $st -warmup $wu -stats 1000000000 -log 1000000000 -save 1000000000 -out $O/$n "$@" > $O/$n.stdout 2>&1; echo "$n rc=$? $(date -u +%T)"; }
for r in 1 2 3; do for c in T0 T1 T2; do
  tim x16-n4-$c-r$r $c 4 $GD/ours-x16.dat 60 10; tim x16-n1-$c-r$r $c 1 $GD/ours-x16.dat 40 5
  tim x4-n4-$c-r$r $c 4 $GD/ours-x4.dat 150 10; tim st-n4-$c-r$r $c 4 $GD/ours-stock.dat 400 20; done; done
for c in T1 T2; do
  tim k-x16-n4-$c $c 4 $GD/ours-x16.dat 60 10 --set poisson.mg_timers=true; tim k-st-n4-$c $c 4 $GD/ours-stock.dat 400 20 --set poisson.mg_timers=true; done
echo "end $(date -u +%FT%TZ)"
