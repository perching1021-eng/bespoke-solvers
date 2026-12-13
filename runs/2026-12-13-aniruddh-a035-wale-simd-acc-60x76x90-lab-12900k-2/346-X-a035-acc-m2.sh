#!/usr/bin/env bash
# A-035: ADR-0003 accuracy gate for A-034 (WALE by rows under omp simd; rounding-level, not bitwise). v4's acc recipe exactly (job 341):
# 60x76x90, np 3 on P-cores 5-7, run.dims=1,3, from the o016 restart, 18923 steps, stats from 1183 every 12, time.cfl 1.0, mg fixed 2 mixed
# cycles; sgs.wale_simd=true (default). Build: A-034 branch 0dbf183 (results/a034-m4.bundle), -Werror. Untimed.
O=$HOME/bespoke-solvers/results/a035acc
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
git fetch -q -f results/a034-m4.bundle aniruddh/A-034-wale-simd:refs/bundles/a034 2>&1 | tail -1
[ -d results/wt-a034 ] || git worktree add -q --detach results/wt-a034 refs/bundles/a034
git -C results/wt-a034 checkout -q -f --detach refs/bundles/a034 && git -C results/wt-a034 log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-a034; B=$R/results/build-a034
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
md5sum $R/results/o016/in/restart.bin $R/results/o016/in/grid-60x76x90.dat > $O/in.md5
k1=$(date -u +%FT%TZ); echo "== start $k1 load $(cut -d' ' -f1 /proc/loadavg)"
OMP_NUM_THREADS=1 mpirun -n 3 --map-by pe-list=5,6,7:ordered --report-bindings $B/channel395 -grid $R/results/o016/in/grid-60x76x90.dat \
  --set time.cfl=1.0 --set run.dims=1,3 $KEYS --set sgs.wale_simd=true \
  -init restart:$R/results/o016/in/restart.bin -steps 18923 -stats 1183 -every 12 -log 50 -save 100000000 -out $O/acc > $O/acc.stdout 2>&1
echo "acc rc=$? $(cat $O/acc/restart.txt 2>/dev/null) $(tail -1 $O/acc/log.txt 2>/dev/null)"
grep -h "WALE:" $O/acc.stdout | head -1
k2=$(date -u +%FT%TZ); sleep 65
mkdir -p $O/clocks; $R/results/queue/clocks.sh $k1 $k2 $O/clocks
echo "end $(date -u +%FT%TZ)"
