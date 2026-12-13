#!/usr/bin/env bash
# A-038 (ad1242d): FFT solver on a 1 x 2 x 4 grid (y-pencil transposes over 2-D sub-communicators) with virtual nodes of 4: blocks on vs off,
# restart.bin cmp (job 376b's FFT case was 1 x 1 x 8, where the block equals the default order). Build of job 376b. lab-2.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a038-default-m2; B=$R/results/build-a038; git -C results/wt-a038 log --oneline -1 | cut -c1-60
G=$O/grid-x16.dat
for v in true false; do
  OMP_NUM_THREADS=1 mpirun -n 8 --bind-to core --map-by core $B/channel395 -grid $G -init laminar --set time.cfl=1.0 --set run.dims=2,4 \
    --set run.node_size=4 --set run.node_blocks=$v -steps 40 -warmup 5 -stats 1000000000 -log 1000000000 -save 40 -out $O/run-fft24-$v > $O/run-fft24-$v.stdout 2>&1 || echo "run $v rc=$?"
  echo "fft24 $v: $(grep -ho 'process grid[^,]*' $O/run-fft24-$v.stdout | tail -n 1) | $(grep -ho 'node placement: .*' $O/run-fft24-$v.stdout | head -n 1 | cut -c1-190)"
done
if cmp -s $O/run-fft24-true/restart.bin $O/run-fft24-false/restart.bin; then echo "restart.bin fft 1x2x4 blocks vs default: IDENTICAL"; else echo "restart.bin fft 1x2x4 blocks vs default: DIFFERS"; fi
echo "end $(date -u +%FT%TZ)"
