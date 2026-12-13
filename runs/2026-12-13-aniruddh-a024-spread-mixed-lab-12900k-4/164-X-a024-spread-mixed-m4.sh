#!/usr/bin/env bash
# A-024 shift test (orch 23:16Z): is poisson.mg_precision=mixed shift-free against the 4 FFT spread runs (a012-spread design)?
# Three full-window mixed runs on different trajectories (different rank counts): np 5 (P-cores 0-4), np 2 (5-6), np 1 (7), from the
# scorecard restart, window of o009-ours-60x76x90-v1 (18923 steps, stats.start 1183, every 12), time.cfl 1, multigrid at the ADR-0009
# operating point (mg_guess zero, mg_tol 0, mg_max_cycles 2) plus mg_precision=mixed. Build: main 228e534 (results/main-228e.bundle). Not timed.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a024-spread; mkdir -p $O
git fetch -q -f results/main-228e.bundle aniruddh/main-228e:refs/bundles/main-228e 2>&1 | tail -1
[ -d results/wt-main228e ] || git worktree add -q --detach results/wt-main228e refs/bundles/main-228e
git -C results/wt-main228e checkout -q -f --detach refs/bundles/main-228e && git -C results/wt-main228e log --oneline -1 | tee $O/commit.txt
W=$R/results/wt-main228e; B=$R/results/build-main228e
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed" $O/ctest.log | tail -2
md5sum $R/results/o016/in/restart.bin $R/results/o016/in/grid-60x76x90.dat > $O/in.md5
MG="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
run() { local n=$1 np=$2 pe=$3; shift 3
  echo "== $n start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
  OMP_NUM_THREADS=1 mpirun -n $np --map-by pe-list=$pe:ordered --report-bindings $B/channel395 -grid $R/results/o016/in/grid-60x76x90.dat \
    --set time.cfl=1.0 "$@" $MG \
    -init restart:$R/results/o016/in/restart.bin -steps 18923 -stats 1183 -every 12 -log 50 -save 100000000 -out $O/$n > $O/$n.stdout 2>&1
  echo "$n rc=$? $(cat $O/$n/restart.txt 2>/dev/null) $(date -u +%FT%TZ)"; }
k1=$(date -u +%FT%TZ)
run mix-np5 5 0,1,2,3,4 --set run.dims=1,5 &
run mix-np2 2 5,6 --set run.dims=1,2 &
run mix-np1 1 7 --set run.dims=1,1 &
wait
k2=$(date -u +%FT%TZ); sleep 65
mkdir -p $O/clocks; $R/results/queue/clocks.sh $k1 $k2 $O/clocks
echo "end $(date -u +%FT%TZ)"
