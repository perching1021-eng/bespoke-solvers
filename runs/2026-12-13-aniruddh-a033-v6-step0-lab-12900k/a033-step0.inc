# A-033 (scorecard v6) step 0, untimed (pre-registration in task A-033): build main 4ce3d82 (A-030 + A-031 + A-032), ctest, then the
# pre-registered checks of this machine. Needs: BUNDLE, O. v5 build = results/build-a029 (main 4a55a18, solvers/ = b428d5a).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
git fetch -q -f results/$BUNDLE main:refs/bundles/a033 2>&1 | tail -1
[ -d results/wt-a033 ] || git worktree add -q --detach results/wt-a033 refs/bundles/a033
git -C results/wt-a033 checkout -q -f --detach refs/bundles/a033 && git -C results/wt-a033 log --oneline -1 | tee $O/commit.txt
B=$R/results/build-a033; A=$R/results/build-a029
[ -x $A/channel395 ] || { echo "v5 build missing"; exit 1; }
cmake -S results/wt-a033/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed|\*\*\*Failed" $O/ctest.log | tail -2
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
NODE="--set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
# identity: gate configuration (explicit grid, its restart), 100 steps, v6 build vs v5 build
ident() { local tag=$1 np=$2 pes=$3 grid=$4 rs=$5; shift 5
  for v in A B; do bd=$A; [ $v = B ] && bd=$B
    OMP_NUM_THREADS=1 mpirun -n $np --map-by pe-list=$pes:ordered $bd/channel395 -grid $grid --set time.cfl=1.0 $KEYS "$@" -init restart:$rs \
      -steps 100 -stats 1000000000 -log 50 -save 100 -out $O/id-$tag-$v > $O/id-$tag-$v.stdout 2>&1 || echo "id-$tag-$v rc=$?"; done
  cmp -s $O/id-$tag-A/restart.bin $O/id-$tag-B/restart.bin && echo "identity $tag (v5 4a55a18 vs v6 4ce3d82): restart.bin IDENTICAL" || echo "identity $tag (v5 4a55a18 vs v6 4ce3d82): restart.bin DIFFERS ($(cmp $O/id-$tag-A/restart.bin $O/id-$tag-B/restart.bin 2>&1 | head -1))"; }
# pick: v6 build, run.dims auto + node alpha/beta, 3 steps from laminar
pick() { local tag=$1 np=$2 grid=$3; shift 3
  OMP_NUM_THREADS=1 mpirun -n $np --bind-to core --map-by core $B/channel395 -grid $grid -init laminar --set time.cfl=1.0 --set run.dims=auto $KEYS $NODE \
    -steps 3 -stats 1000000000 -log 1000000000 -save 1000000000 -out $O/pk-$tag "$@" > $O/pk-$tag.stdout 2>&1 || echo "pk-$tag rc=$?"
  echo "pick $tag: $(grep -h 'process grid (multigrid)' $O/pk-$tag.stdout | head -1 | sed 's/.*multigrid)[^:]*: //' | cut -d, -f1)"; }
timingpicks() { local G=$1
  for s in stock x4 x16; do for np in 1 2 4; do pick $s-n$np $np $G/ours-$s.dat; done; done; }
# keys off: v6 defaults vs v6 with the four new keys off, gate configuration, 100 steps (shows the defaults are what changed; bitwise)
OFF="--set poisson.mg_smooth_fused=false --set poisson.mg_fuse_min_bytes=4194304 --set poisson.mg_restrict_fused=false --set poisson.projection_fused=false"
keysoff() { local tag=$1 np=$2 pes=$3 grid=$4 rs=$5; shift 5
  OMP_NUM_THREADS=1 mpirun -n $np --map-by pe-list=$pes:ordered $B/channel395 -grid $grid --set time.cfl=1.0 $KEYS $OFF "$@" -init restart:$rs \
    -steps 100 -stats 1000000000 -log 50 -save 100 -out $O/off-$tag > $O/off-$tag.stdout 2>&1 || echo "off-$tag rc=$?"
  echo "keys-off $tag info: $(grep -o '"poisson_mg_smooth_fused": *"[a-z]*"\|"poisson_mg_restrict_fused": *"[a-z]*"\|"poisson_projection_fused": *"[a-z]*"' $O/off-$tag/run.json | tr '\n' ' ')"
  cmp -s $O/id-$tag-B/restart.bin $O/off-$tag/restart.bin && echo "keys-off $tag (v6 defaults vs v6 all four keys off): restart.bin IDENTICAL" || echo "keys-off $tag: restart.bin DIFFERS ($(cmp $O/id-$tag-B/restart.bin $O/off-$tag/restart.bin 2>&1 | head -1))"; }
