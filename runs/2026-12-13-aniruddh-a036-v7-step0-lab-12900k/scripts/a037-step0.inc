# A-036 / scorecard v7 step 0 (stage 4 of the pre-registration in A-036), untimed. Queue ONLY after stage 1 PASSES.
# Build: main from results/a037b.bundle (#121 OURS_STEPS merged; solvers/ must equal 75d812b, A-036's and stage 1's solver), ctest.
# (1) auto picks (A-028 chooser, v6 keys, node alpha/beta) at the 9 timing points on 40x50x48 boxes, grids exactly as
#     bench/perf_channel395.sh makes them; (2) one --mpicount run at x16 np 4 (30 steps, warmup 5) for v9's communication check.
# Needs: MACHINE, O.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
mkdir -p $O
git fetch -q -f results/a037b.bundle main:refs/bundles/a037b 2>&1 | tail -n 1
[ -d results/wt-a037b ] || git worktree add -q --detach results/wt-a037b refs/bundles/a037b
git -C results/wt-a037b checkout -q -f --detach refs/bundles/a037b && git -C results/wt-a037b log --oneline -1 | tee $O/commit.txt
git -C results/wt-a037b diff --quiet 75d812b HEAD -- solvers/ && echo "solvers/ tree equals 75d812b" | tee -a $O/commit.txt || { echo "solvers/ differs from 75d812b: stop"; exit 1; }
grep -q OURS_STEPS results/wt-a037b/bench/perf_channel395.sh || { echo "harness lacks OURS_STEPS (#121): stop"; exit 1; }
W=$R/results/wt-a037b; B=$R/results/build-perf-a037
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -n 30 $O/build.log; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed" $O/ctest.log
make -C $W/bench/mpicount > $O/mpicount-build.log 2>&1 || { echo "mpicount build failed"; tail -n 20 $O/mpicount-build.log; exit 1; }
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
NODE="--set run.grid_alpha_s=5e-7 --set run.grid_beta_s_per_byte=4.7e-10"
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
G=$O/grids; mkdir -p $G
for s in stock:1:1 x4:2:2 x16:4:4; do IFS=: read -r n ax az <<< "$s"
  python3 $W/solvers/channel395/tools/make_grid.py --nx $((40 * ax)) --ny 50 --nz $((48 * az)) --lx $((4 * ax)) --lz $((2 * az)) -o $G/ours-$n.dat > /dev/null; done
md5sum $G/*.dat > $O/grids.md5
pick() { local tag=$1 np=$2 grid=$3; shift 3
  OMP_NUM_THREADS=1 mpirun -n $np --bind-to core --map-by core $B/channel395 -grid $grid -init laminar --set time.cfl=1.0 --set run.dims=auto $KEYS $NODE \
    -steps 3 -stats 1000000000 -log 1000000000 -save 1000000000 -out $O/pk-$tag "$@" > $O/pk-$tag.stdout 2>&1 || echo "pk-$tag rc=$?"
  echo "pick $tag: $(grep -h 'process grid (multigrid)' $O/pk-$tag.stdout | head -n 1 | sed 's/.*multigrid)[^:]*: //' | cut -d, -f1) | $(grep -h 'process grid (multigrid) auto' $O/pk-$tag.stdout | sed 's/.*INFO \] //' | cut -c1-220)"; }
waitidle || { echo "machine not idle"; exit 1; }
echo "== picks $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for s in stock x4 x16; do for np in 1 2 4; do pick $s-n$np $np $G/ours-$s.dat; done; done
echo "== mpicount x16 np 4 $(date -u +%FT%TZ)"
(cd $W && python3 bench/run_scaling.py --machine $MACHINE --slug a037-mpicount-x16-m40x50x48-np4 --np 4 --threads 1 --repeats 1 --mpicount \
  --outdir $O/mpc --question "A-036 v7 step 0: per-step MPI calls/bytes at x16 np 4 on 40x50x48 boxes (v6 keys, run.dims auto, node alpha/beta), for v9's communication check" \
  --cmd "mpirun -n {np} --bind-to core --map-by core $B/channel395 -grid $G/ours-x16.dat -init laminar --set time.cfl=1.0 --set run.dims=auto $KEYS $NODE -steps 30 -save 1000000000 -stats 1000000000 -log 1000000000 -warmup 5 -out {out}") 2>&1 | tail -n 4
echo "end $(date -u +%FT%TZ)"
