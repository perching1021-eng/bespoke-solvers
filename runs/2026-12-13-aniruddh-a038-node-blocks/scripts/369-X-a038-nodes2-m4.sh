#!/usr/bin/env bash
# A-038 (commit 54ed214): node-aware placement. Build + full ctest (test_procgrid: block choice and off-node counts vs the card's formula; Rerun of 368 (its test failed to build: -Wshadow).
# restart_test node-blocks: bitwise with virtual nodes) + the solver on x16 np 8 (2x1x4 auto) with virtual nodes of 4: blocks on vs off,
# restart.bin cmp and the off-node counts from the log; and one real node (no run.node_size): the identity mapping. No timing. lab-4.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a038-nodes2-m4; mkdir -p $O
git fetch -q -f results/a038.bundle aniruddh/A-038-node-blocks:refs/bundles/a038 2>&1 | tail -n 1
[ -d results/wt-a038 ] || git worktree add -q --detach results/wt-a038 refs/bundles/a038
git -C results/wt-a038 checkout -q -f --detach refs/bundles/a038 && git -C results/wt-a038 log --oneline -1 | cut -c1-100 | tee $O/commit.txt
[ "$(git -C results/wt-a038 rev-parse --short HEAD)" = 54ed214 ] || { echo "wt-a038 is not at 54ed214"; exit 1; }
W=$R/results/wt-a038; B=$R/results/build-a038
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release -DCH395_WARNINGS_AS_ERRORS=ON > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; grep -m5 -B2 -A8 "error" $O/build.log | head -n 40; exit 1; }
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
waitidle || { echo "machine not idle"; exit 1; }
echo "== ctest $(date -u +%FT%TZ)"; ctest --test-dir $B --output-on-failure > $O/ctest.log 2>&1; echo "ctest rc=$?"; grep -E "tests passed|tests failed" $O/ctest.log
grep -h "node-blocks\|test_procgrid\|CHECK failed" $O/ctest.log | cut -c1-220
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
G=$O/grid-x16.dat; python3 $W/solvers/channel395/tools/make_grid.py --nx 160 --ny 50 --nz 192 --lx 16 --lz 8 -o $G > /dev/null
for c in on:true:4 off:false:4 real:true:0; do IFS=: read -r tag nb ns <<< "$c"
  OMP_NUM_THREADS=1 mpirun -n 8 --bind-to core --map-by core $B/channel395 -grid $G -init laminar --set time.cfl=1.0 --set run.dims=auto $KEYS \
    --set run.node_blocks=$nb --set run.node_size=$ns -steps 40 -warmup 5 -stats 1000000000 -log 1000000000 -save 40 -out $O/run-$tag > $O/run-$tag.stdout 2>&1 || echo "run $tag rc=$?"
  echo "$tag: $(grep -ho 'node placement: .*' $O/run-$tag.stdout | head -n 1 | cut -c1-230)"
done
for t in off real; do if cmp -s $O/run-on/restart.bin $O/run-$t/restart.bin; then echo "restart.bin on vs $t: IDENTICAL"; else echo "restart.bin on vs $t: DIFFERS"; fi; done
echo "end $(date -u +%FT%TZ)"
