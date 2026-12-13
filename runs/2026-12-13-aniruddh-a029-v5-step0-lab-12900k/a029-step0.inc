# A-029 (scorecard v5) step 0, untimed (pre-registration in task A-029): build main 4a55a18 (solvers/ = b428d5a), ctest, then the
# pre-registered checks of this machine. Needs: BUNDLE, O, ROLE (d1 | m2 | m4). v4 build = results/build-a025 (a43b709).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
git fetch -q -f results/$BUNDLE main:refs/bundles/a029 2>&1 | tail -1
[ -d results/wt-a029 ] || git worktree add -q --detach results/wt-a029 refs/bundles/a029
git -C results/wt-a029 checkout -q -f --detach refs/bundles/a029 && git -C results/wt-a029 log --oneline -1 | tee $O/commit.txt
B=$R/results/build-a029; A=$R/results/build-a025
[ -x $A/channel395 ] || { echo "v4 build missing"; exit 1; }
cmake -S results/wt-a029/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log | tail -2
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
NODE="--set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
# identity: v4 gate configuration (explicit grid, its restart), 100 steps, v5 build vs v4 build
ident() { local tag=$1 np=$2 pes=$3 grid=$4 rs=$5; shift 5
  for v in A B; do bd=$A; [ $v = B ] && bd=$B
    OMP_NUM_THREADS=1 mpirun -n $np --map-by pe-list=$pes:ordered $bd/channel395 -grid $grid --set time.cfl=1.0 $KEYS "$@" -init restart:$rs \
      -steps 100 -stats 1000000000 -log 50 -save 100 -out $O/id-$tag-$v > $O/id-$tag-$v.stdout 2>&1 || echo "id-$tag-$v rc=$?"; done
  cmp -s $O/id-$tag-A/restart.bin $O/id-$tag-B/restart.bin && echo "identity $tag (v4 a43b709 vs v5): restart.bin IDENTICAL" || echo "identity $tag (v4 a43b709 vs v5): restart.bin DIFFERS ($(cmp $O/id-$tag-A/restart.bin $O/id-$tag-B/restart.bin 2>&1 | head -1))"; }
# pick: v5 build, run.dims auto + node alpha/beta, 3 steps from laminar
pick() { local tag=$1 np=$2 grid=$3; shift 3
  OMP_NUM_THREADS=1 mpirun -n $np --bind-to core --map-by core $B/channel395 -grid $grid -init laminar --set time.cfl=1.0 --set run.dims=auto $KEYS $NODE \
    -steps 3 -stats 1000000000 -log 1000000000 -save 1000000000 -out $O/pk-$tag "$@" > $O/pk-$tag.stdout 2>&1 || echo "pk-$tag rc=$?"
  echo "pick $tag: $(grep -h 'process grid (multigrid)' $O/pk-$tag.stdout | head -1 | sed 's/.*multigrid)[^:]*: //' | cut -d, -f1)"; }
timingpicks() { local G=$1
  for s in stock x4 x16; do for np in 1 2 4; do pick $s-n$np $np $G/ours-$s.dat; done; done; }
