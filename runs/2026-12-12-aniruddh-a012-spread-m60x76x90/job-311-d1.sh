#!/usr/bin/env bash
# A-012 spread check: is mg tol 1e-1's eps_U+ (0.0461/0.0464, final build) shifted from FFT's (0.0498 v1, 0.0497 job 310), or is that the
# run-to-run (chaotic) spread? Two more full-window runs of mg from the scorecard restart at other rank counts (np 6 on P-cores 0-5,
# np 2 on 6-7), same settings as a012-acc2 / job 310 (time.cfl 1, all, 18923 steps, stats.start 1183, every 12, log 50).
# Code: results/a012div.bundle, branch aniruddh/A-012-div-rms cc12fde (main 884e9a5 + rms|div| log column).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a012-spread-mg; mkdir -p $O
git fetch -q -f results/a012div.bundle aniruddh/A-012-div-rms:refs/bundles/a012div 2>&1 | tail -1
[ -d results/wt-a012div ] || git worktree add -q --detach results/wt-a012div refs/bundles/a012div
git -C results/wt-a012div checkout -q -f --detach refs/bundles/a012div && git -C results/wt-a012div log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-a012div; B=$R/results/build-a012div
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
md5sum $R/results/o016/in/restart.bin > $O/in.md5
run() { # name np pe-list extra...
  local n=$1 np=$2 pe=$3; shift 3
  echo "== $n start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
  OMP_NUM_THREADS=1 mpirun -n $np --map-by pe-list=$pe:ordered --report-bindings $B/channel395 -grid $R/results/o016/in/grid-60x76x90.dat \
    --set time.cfl=1.0 "$@" \
    -init restart:$R/results/o016/in/restart.bin -steps 18923 -stats 1183 -every 12 -log 50 -save 100000000 -out $O/$n > $O/$n.stdout 2>&1
  echo "$n rc=$? $(cat $O/$n/restart.txt 2>/dev/null) $(date -u +%FT%TZ)"
}
k1=$(date -u +%FT%TZ)
run mg-np6 6 0,1,2,3,4,5 --set run.dims=1,6 --set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=1e-1 &
run mg-np2 2 6,7 --set run.dims=1,2 --set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=1e-1 &
wait
k2=$(date -u +%FT%TZ); sleep 65
mkdir -p $O/clocks; $R/results/queue/clocks.sh $k1 $k2 $O/clocks
echo "end $(date -u +%FT%TZ)"
