#!/usr/bin/env bash
# A-016 follow-up: accuracy with FP32 multigrid cycles (poisson.mg_precision=mixed) against the DNS, at the scorecard v3 operating point.
# Two runs together, same build (results/build-perf-a021b = 5ed565b, main b02603a's solver tree), same window as v3's acc (job 319 on lab-2):
#   60x76x90 from the o009 s1 spin-up restart (results/o016/in, md5 as lab-2's), 18923 steps, stats.start 1183, every 12, np 3 (1x1x3),
#   2 fixed V(2,1) cycles; mix on P-cores 5-7, dbl (FP64, the v3 configuration) on P-cores 0-2. Not timed.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a016acc; mkdir -p $O; B=$R/results/build-perf-a021b
[ -x $B/channel395 ] || { echo "missing build"; exit 1; }
git -C results/wt-a021b log --oneline -1 | tee $O/commit.txt
md5sum $R/results/o016/in/restart.bin $R/results/o016/in/grid-60x76x90.dat > $O/in.md5
MG="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2"
k1=$(date -u +%FT%TZ); echo "== start $k1 load $(cut -d' ' -f1 /proc/loadavg)"
OMP_NUM_THREADS=1 mpirun -n 3 --map-by pe-list=5,6,7:ordered --report-bindings $B/channel395 -grid $R/results/o016/in/grid-60x76x90.dat \
  --set time.cfl=1.0 --set run.dims=1,3 $MG --set poisson.mg_precision=mixed \
  -init restart:$R/results/o016/in/restart.bin -steps 18923 -stats 1183 -every 12 -log 50 -save 100000000 -out $O/mix > $O/mix.stdout 2>&1 &
OMP_NUM_THREADS=1 mpirun -n 3 --map-by pe-list=0,1,2:ordered --report-bindings $B/channel395 -grid $R/results/o016/in/grid-60x76x90.dat \
  --set time.cfl=1.0 --set run.dims=1,3 $MG \
  -init restart:$R/results/o016/in/restart.bin -steps 18923 -stats 1183 -every 12 -log 50 -save 100000000 -out $O/dbl > $O/dbl.stdout 2>&1 &
wait
k2=$(date -u +%FT%TZ); sleep 65
mkdir -p $O/clocks; $R/results/queue/clocks.sh $k1 $k2 $O/clocks
for n in mix dbl; do echo "$n: $(cat $O/$n/restart.txt 2>/dev/null) $(tail -1 $O/$n/log.txt 2>/dev/null | cut -c1-200)"; done
echo "end $(date -u +%FT%TZ)"
