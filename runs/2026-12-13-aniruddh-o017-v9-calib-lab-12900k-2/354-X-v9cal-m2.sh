#!/usr/bin/env bash
# A-036 / v9 projection calibration (the v7 pre-registration's v9 item: v8c's model and v8c's own fit on the new blocks). v8c calibrated
# ours' compute on box-spacing blocks of the shape a sized run has (A-027, lab-4 jobs 173-175: Ny 76, 60x76x90 spacing, 2x1x2, np 4). The
# v7 box is 40x50x48 (spec #120), so every per-rank block now has Ny 50 and dx = 4/40, dz = 2/48: re-measure the same set on that spacing.
# Same method as 173-175: np 4 on 2x1x2, 1 thread, pinned, mpicount on (no injection), long runs interleaved over 3 rounds (order reversed in
# even rounds), then one short run each; step counts = 173-175's x 76/50 (same cells per run for the same nx x nz). Untimed for the card.
# Binary: results/build-a037 (stage 1's build, e4ad257, solvers/ == 75d812b = the v7 solver), keys = v7's (mg mixed, 2 fixed V(2,1)).
#   b8 16x50x16 (3.2k/rank) b12 24x50x24 (7.2k) b16 32x50x32 (12.8k) b32 64x50x64 (51.2k) b36 72x50x72 (64.8k) b48 96x50x96 (115k)
#   b64 128x50x128 (205k) b96 192x50x192 (461k) x22 = the v7 x16 mesh 160x50x192 on 2x1x2 (384k; v8c's x16 anchor was 2x1x2 too)
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
M=aniruddh-lab-12900k-2; O=results/v9cal-m2; ROUNDS=3
W=$R/results/wt-a037; BIN=$R/results/build-a037/channel395
git -C $W diff --quiet 75d812b HEAD -- solvers/ || { echo "wt-a037 solvers/ differs from 75d812b"; exit 1; }
[ -x $BIN ] || { echo "no $BIN"; exit 1; }
make -C $W/bench/mpicount > /dev/null 2>&1 || { echo "mpicount build failed"; exit 1; }
PIN="--bind-to core --map-by core"
MG="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
COMMON="-init laminar --set time.cfl=1.0 -save 1000000000 -stats 1000000000 -log 1000000000 -warmup 5"
mkdir -p $O/grids; git -C $W log --oneline -1 | tee $O/commit.txt; cp $R/results/a025/jobs/354-X-v9cal-m2.sh $O/
mk() { python3 $W/solvers/channel395/tools/make_grid.py --nx $2 --ny 50 --nz $3 --lx $(python3 -c "print($2/10)") --lz $(python3 -c "print($3*2/48)") -o $O/grids/$1.dat > /dev/null || exit 1; }
mk b8 16 16; mk b12 24 24; mk b16 32 32; mk b32 64 64; mk b36 72 72; mk b48 96 96; mk b64 128 128; mk b96 192 192; mk x22 160 192
md5sum $O/grids/*.dat > $O/grids.md5
spec() {  # name -> "grid px pz long short"
  case $1 in
    b8) echo "b8.dat 2 2 1525 385";;   b12) echo "b12.dat 2 2 1225 310";;  b16) echo "b16.dat 2 2 920 235";;
    b32) echo "b32.dat 2 2 310 85";;   b36) echo "b36.dat 2 2 310 85";;    b48) echo "b48.dat 2 2 190 55";;
    b64) echo "b64.dat 2 2 160 45";;   b96) echo "b96.dat 2 2 100 30";;    x22) echo "x22.dat 2 2 100 30";;
  esac; }
one() {  # name kind round
  set -- $1 $2 $3 $(spec $1); local n=$1 k=$2 r=$3 g=$4 px=$5 pz=$6 st
  [ $k = long ] && st=$7 || st=$8
  python3 bench/run_scaling.py --mpicount --machine $M --slug v9cal-$n-$k-r$r --np 4 --threads 1 --repeats 1 --outdir $R/$O/$n-$k-r$r \
    --question "v9 calibration block: $n ($g, px $px pz $pz, Ny 50, 40x50x48 box spacing), np 4, $k" \
    --cmd "mpirun -n {np} $PIN $BIN -grid $R/$O/grids/$g $COMMON $MG --set run.px=$px --set run.dims=1,$pz -steps $st -out {out}" 2>&1 | tail -n 1; }
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
cd $W
waitidle || exit 3
k1=$(date -u +%FT%TZ)
ALL="b8 b12 b16 b32 b36 b48 b64 b96 x22"; REV="x22 b96 b64 b48 b36 b32 b16 b12 b8"
for r in $(seq $ROUNDS); do
  if [ $((r % 2)) = 1 ]; then L=$ALL; else L=$REV; fi
  for n in $L; do one $n long $r; done
done
for n in $ALL; do one $n short 1; done
k2=$(date -u +%FT%TZ); sleep 65
[ -x $R/results/queue/clocks.sh ] && $R/results/queue/clocks.sh $k1 $k2 $R/$O/*/record
echo "end $(date -u +%FT%TZ)"
