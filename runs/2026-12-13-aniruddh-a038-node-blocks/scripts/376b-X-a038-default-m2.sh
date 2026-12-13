#!/usr/bin/env bash
# A-038 (commit ad1242d): run.node_blocks on by default. Build + full ctest; then 40 steps from laminar on x16 np 8 with virtual nodes of 4:
# (1) FFT solver (1 x py x pz grid, all-to-all transposes): blocks on vs off, restart.bin cmp; (2) multigrid: the default (no key) vs
# explicit false and true, cmp, and the log line of each. No timing. lab-2.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a038-default-m2; mkdir -p $O
git fetch -q -f results/a038.bundle aniruddh/A-038-node-blocks:refs/bundles/a038 2>&1 | tail -n 1
[ -d results/wt-a038 ] || git worktree add -q --detach results/wt-a038 refs/bundles/a038
git -C results/wt-a038 checkout -q -f --detach refs/bundles/a038 && git -C results/wt-a038 log --oneline -1 | cut -c1-100 | tee $O/commit.txt
[ "$(git -C results/wt-a038 rev-parse --short HEAD)" = ad1242d ] || { echo "wt-a038 is not at ad1242d"; exit 1; }
W=$R/results/wt-a038; B=$R/results/build-a038
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; grep -m5 -B2 -A8 "error" $O/build.log | head -n 40; exit 1; }
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
waitidle || { echo "machine not idle"; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed" $O/ctest.log
grep -hE "node-blocks|test_procgrid: all" $B/Testing/Temporary/LastTest.log | cut -c1-160
G=$O/grid-x16.dat; python3 $W/solvers/channel395/tools/make_grid.py --nx 160 --ny 50 --nz 192 --lx 16 --lz 8 -o $G > /dev/null
MG="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
one() { local tag=$1; shift
  OMP_NUM_THREADS=1 mpirun -n 8 --bind-to core --map-by core $B/channel395 -grid $G -init laminar --set time.cfl=1.0 --set run.dims=auto "$@" \
    -steps 40 -warmup 5 -stats 1000000000 -log 1000000000 -save 40 -out $O/run-$tag > $O/run-$tag.stdout 2>&1 || echo "run $tag rc=$?"
  echo "$tag: $(grep -ho 'node placement: .*' $O/run-$tag.stdout | head -n 1 | cut -c1-200)"; }
one fft-on --set run.node_size=4 --set run.node_blocks=true
one fft-off --set run.node_size=4 --set run.node_blocks=false
one mg-default $MG
one mg-false $MG --set run.node_blocks=false
one mg-v4default $MG --set run.node_size=4
one mg-v4false $MG --set run.node_size=4 --set run.node_blocks=false
for p in fft-on:fft-off mg-default:mg-false mg-v4default:mg-v4false mg-default:mg-v4default; do a=${p%%:*}; b=${p##*:}
  if cmp -s $O/run-$a/restart.bin $O/run-$b/restart.bin; then echo "restart.bin $a vs $b: IDENTICAL"; else echo "restart.bin $a vs $b: DIFFERS"; fi; done
echo "end $(date -u +%FT%TZ)"
