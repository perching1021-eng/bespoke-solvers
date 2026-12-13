#!/usr/bin/env bash
# A-027 fourth step: the strong problem holds 6.84e9 of our cells, so at 1e4 ranks a rank has 684k cells (a sized block ~95x76x95) and at
# 3e4 228k. v8c takes those from x4 2x1x2 (60x76x90, 410k) and b48 (175k). Measure the sized blocks: b96 192x76x192 (96x76x96 = 700k/rank)
# and b64 128x76x128 (64x76x64 = 311k), box spacing, 2x1x2, with b48 as anchor. Original 174 header follows.
# A-027 third step: the strong range at 3e4-1e6 ranks has 33k-1k cells per rank, i.e. blocks of ~21x76x21 down to ~4x76x4 at the box
# resolution, smaller than any calibration point (rows get short again). Measure the box-spacing blocks that a sized run has there:
# b16 32x76x32 (16x76x16 = 19.5k/rank), b12 24x76x24 (12x76x12 = 10.9k), b8 16x76x16 (8x76x8 = 4.9k), all 2x1x2, with b36 as anchor.
# Longer runs (more steps) at the small sizes, so the long-short difference is well resolved. Original 173 header follows.
# A-027 second step: job 172 found hierarchy-sized blocks (c32, c48) 25-33 % cheaper per cell than stock/x4 4x1x1, but their meshes had
# other spacing (dx/dz 2 instead of the scorecard box's 3), so their hierarchy coarsened x and z together from the top. Here the blocks
# keep the BOX spacing (dx 4/60, dz 2/90): b32 64x76x64 (lx 64/15, lz 64/45), b36 72x76x72 (36x76x36 per rank = 98.5k, ~stock's 102.6k),
# b48 96x76x96, all on 2x1x2; anchors s41, s22 as in 172. Original 172 header follows.
# O-017 follow-up (orch-approved 01:26Z item 4): multigrid block shape at np 4. v8/v8b calibrate ours' strong range 1e4-1e5 on 4x1x1 blocks
# with 15-cell (stock) and 30-cell (x4) x rows; a sized run at 1e4 ranks of a 1e9-cell mesh has ~1e5 cells per rank = ~36x76x36. Same
# binary and keys as job 170 (a43b709 perf build, mg mixed, 2 fixed V(2,1)). Configs (np 4, 1 thread, pinned):
#   s41 stock 60x76x90 px4 pz1 (15x76x90, auto's choice)  s22 stock px2 pz2 (30x76x45)    -> same mesh, layout only (102.6k/rank)
#   x41 x4 120x76x180 px4 pz1 (30x76x180)                 x22 x4 px2 pz2 (60x76x90)       -> same mesh, layout only (410k/rank)
#   c32 64x76x64 px2 pz2 (32x76x32, 77.8k/rank)           c48 96x76x96 px2 pz2 (48x76x48, 175k/rank)  -> hierarchy-sized blocks
# Long runs interleaved over 3 rounds (config order reversed in even rounds), mpicount on (no injection), then one short run each, so the
# stock and x4 layouts can be fed to geometry.calibrate in place of 4x1x1.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
M=aniruddh-lab-12900k-4; O=results/blockshape4-m4; ROUNDS=3
W=$R/results/wt-a025; BIN=$R/results/build-perf-a025/channel395; G0=$W/results/bench/perf-$M-m60x76x90-mgf2m/grids
PIN="--bind-to core --map-by core"
MG="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
COMMON="-init laminar --set time.cfl=1.0 -save 1000000000 -stats 1000000000 -log 1000000000 -warmup 5"
mkdir -p $O/grids; git -C $W log --oneline -1 | tee $O/commit.txt; cp $R/results/a025/jobs/175-X-blockshape4-m4.sh $O/ 2>/dev/null
python3 $W/solvers/channel395/tools/make_grid.py --nx 96 --ny 76 --nz 96 --lx 6.4 --lz 2.1333333333333333 -o $O/grids/b48.dat > /dev/null || exit 1
python3 $W/solvers/channel395/tools/make_grid.py --nx 128 --ny 76 --nz 128 --lx 8.533333333333333 --lz 2.8444444444444446 -o $O/grids/b64.dat > /dev/null || exit 1
python3 $W/solvers/channel395/tools/make_grid.py --nx 192 --ny 76 --nz 192 --lx 12.8 --lz 4.266666666666667 -o $O/grids/b96.dat > /dev/null || exit 1
spec() {  # name -> "grid px pz long short"
  case $1 in
    b48) echo "b48.dat 2 2 125 35";;   b64) echo "b64.dat 2 2 105 30";;
    b96) echo "b96.dat 2 2 65 20";;
  esac; }
one() {  # name kind round
  set -- $1 $2 $3 $(spec $1); local n=$1 k=$2 r=$3 g=$4 px=$5 pz=$6 st
  [ $k = long ] && st=$7 || st=$8
  python3 bench/run_scaling.py --mpicount --machine $M --slug bs4-$n-$k-r$r --np 4 --threads 1 --repeats 1 --outdir $R/$O/$n-$k-r$r \
    --question "O-017 block shape: $n ($g, px $px pz $pz), np 4, $k" \
    --cmd "mpirun -n {np} $PIN $BIN -grid $R/$O/grids/$g $COMMON $MG --set run.px=$px --set run.dims=1,$pz -steps $st -out {out}" 2>&1 | tail -n 1; }
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
cd $W
waitidle || exit 3
k1=$(date -u +%FT%TZ)
for r in $(seq $ROUNDS); do
  if [ $((r % 2)) = 1 ]; then L="b48 b64 b96"; else L="b96 b64 b48"; fi
  for n in $L; do one $n long $r; done
done
for n in b48 b64 b96; do one $n short 1; done
k2=$(date -u +%FT%TZ); sleep 65
$R/results/queue/clocks.sh $k1 $k2 $R/$O/*/record
echo "end $(date -u +%FT%TZ)"
