#!/usr/bin/env bash
# A-036 / v9: ours' multigrid latency exposure on the v7 mesh (40x50x48 boxes). The v9 draft keeps v8b's 1.137, measured on 60x76x90
# (lab-4 job 170, d1 job 330: interleaved base / inj 20 us pairs, 5 rounds, np 4, stock 'mgs' primary, x16 'mgx'). Same recipe here
# (expo-body.inc's cfg/one, unchanged), on the v7 solver (build-a037: e4ad257, solvers/ == 75d812b) and the v7 mesh: stock 40x50x48 and
# x16 160x50x192, run.dims auto (1x1x4 at np 4, as step 0 picked), steps = 170's x 410400/96000 (mgs 875, mgx 260). Untimed for the card.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
M=aniruddh-lab-12900k-2; O=results/v9expo-m2; ROUNDS=5
W=$R/results/wt-a037; BIN=$R/results/build-a037/channel395; GRID=$R/$O/grids; WIS=/dev/null
git -C $W diff --quiet 75d812b HEAD -- solvers/ || { echo "wt-a037 solvers/ differs from 75d812b"; exit 1; }
mkdir -p $GRID; git -C $W log --oneline -1 | tee $O/commit.txt; cp $R/results/a025/jobs/expo-body.inc $R/results/a025/jobs/355-X-v9expo-m2.sh $O/
python3 $W/solvers/channel395/tools/make_grid.py --nx 40 --ny 50 --nz 48 --lx 4 --lz 2 -o $GRID/ours-stock.dat > /dev/null || exit 1
python3 $W/solvers/channel395/tools/make_grid.py --nx 160 --ny 50 --nz 192 --lx 16 --lz 8 -o $GRID/ours-x16.dat > /dev/null || exit 1
md5sum $GRID/*.dat > $O/grids.md5
. $R/results/a025/jobs/expo-body.inc
# expo-body's cfg hard-codes 205 / 60 steps; v7's mesh needs 875 / 260 for the same cell-steps per run
cfg() { local n=$1 r=$2 o=$3 a b
  if [ $o = 0 ]; then a=0; b=20; else a=20; b=0; fi
  for inj in $a $b; do local t; [ $inj = 0 ] && t=base || t=inj
    case $n in
      mgs) one mgs-$t-r$r $inj 1 $BIN $GRID/ours-stock.dat 875 $MG ;;
      mgx) one mgx-$t-r$r $inj 1 $BIN $GRID/ours-x16.dat 260 $MG ;;
    esac; done; }
cd $W
make -C bench/mpicount > /dev/null 2>&1 || { echo "mpicount build failed"; exit 1; }
waitidle || exit 3
k1=$(date -u +%FT%TZ)
for r in $(seq $ROUNDS); do o=$(( (r + 1) % 2 )); for c in mgs mgx; do cfg $c $r $o; done; done
k2=$(date -u +%FT%TZ); sleep 65
$R/results/queue/clocks.sh $k1 $k2 $R/$O/*/record
echo "end $(date -u +%FT%TZ)"
