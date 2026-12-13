#!/usr/bin/env bash
# A-028 (grid chooser) evidence 2: np 4 pairs where the target-network halo term trades span for halo bytes. The refitted model
# (compute c n ((1-f) + f s)(1 + r0/nx), f 0.37, r0 6, + target halo) picks 1x1x4 at x16 np 4 (span 1.14, fewest halo bytes) over
# 2x1x2 (span 1.02; the scorecard v4 grid), and puts x4 np 4 1x1x4 (span 1.58) within 0.4 % of 2x1x2. Neither 1x1x4 is measured.
# Pairs at np 4, explicit grids, 3 interleaved rounds, long runs only: x22 x4 2x1x2 / x14 x4 1x1x4; y22 x16 2x1x2 / y14 x16 1x1x4.
# Original 176 header follows.
# A-028 (grid chooser) evidence: the np 2 pairs, to fit the row-length term on more than A-027's two np 4 pairs. The new model flips
# x4 np 2 (2x1x1 -> 1x1x2) by 1.5 %, unmeasured. Pairs at np 2, explicit grids, 3 interleaved rounds, long runs only (no calibration
# use): s21 stock 2x1x1 / s12 stock 1x1x2; x21 x4 2x1x1 / x12 x4 1x1x2; y21 x16 2x1x1 / y12 x16 1x1x2. Original 172 header follows.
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
M=aniruddh-lab-12900k-4; O=results/gridpairs-np4-m4; ROUNDS=3
W=$R/results/wt-a025; BIN=$R/results/build-perf-a025/channel395; G0=$W/results/bench/perf-$M-m60x76x90-mgf2m/grids
PIN="--bind-to core --map-by core"
MG="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
COMMON="-init laminar --set time.cfl=1.0 -save 1000000000 -stats 1000000000 -log 1000000000 -warmup 5"
mkdir -p $O/grids; git -C $W log --oneline -1 | tee $O/commit.txt; cp $R/results/a025/jobs/177-X-gridpairs-np4-m4.sh $O/ 2>/dev/null
cp $G0/ours-stock.dat $G0/ours-x4.dat $G0/ours-x16.dat $O/grids/
spec() {  # name -> "grid px pz long short"
  case $1 in
    x22) echo "ours-x4.dat 2 2 125 35";;    x14) echo "ours-x4.dat 1 4 125 35";;
    y22) echo "ours-x16.dat 2 2 40 15";;    y14) echo "ours-x16.dat 1 4 40 15";;
  esac; }
one() {  # name kind round
  set -- $1 $2 $3 $(spec $1); local n=$1 k=$2 r=$3 g=$4 px=$5 pz=$6 st
  [ $k = long ] && st=$7 || st=$8
  python3 bench/run_scaling.py --mpicount --machine $M --slug gp4-$n-$k-r$r --np 4 --threads 1 --repeats 1 --outdir $R/$O/$n-$k-r$r \
    --question "O-017 block shape: $n ($g, px $px pz $pz), np 4, $k" \
    --cmd "mpirun -n {np} $PIN $BIN -grid $R/$O/grids/$g $COMMON $MG --set run.px=$px --set run.dims=1,$pz -steps $st -out {out}" 2>&1 | tail -n 1; }
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
cd $W
waitidle || exit 3
k1=$(date -u +%FT%TZ)
for r in $(seq $ROUNDS); do
  if [ $((r % 2)) = 1 ]; then L="x22 x14 y22 y14"; else L="y14 y22 x14 x22"; fi
  for n in $L; do one $n long $r; done
done
k2=$(date -u +%FT%TZ); sleep 65
$R/results/queue/clocks.sh $k1 $k2 $R/$O/*/record
echo "end $(date -u +%FT%TZ)"
