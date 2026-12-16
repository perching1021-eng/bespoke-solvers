#!/usr/bin/env bash
# v11b calibration, job 543 = job 542 with long runs ~12 s (A-072; pre-registration results/v11b/prereg-v11b.md, sent to orch 07:21 UTC 16 Dec before any run; HUMAN DECISION
# 07:16: timing on lab-4 now, v9a2 method). Job 385's recipe on D1 blocks, one binary: main f2e2835a with the v9 keys (the three A-071
# keys set true = the new defaults' path, bitwise per host6 jobs 018 and 019). np 4 on 2x1x2, 1 thread, pinned, mpicount on, no injection;
# blocks b8..b96 + d1x16 (Ny 50, 60x50x48 box spacing: lx = nx/15, lz = 2 nz/48); v9a2 method: setarch -R, 60 s pre-burn (triad on
# the run's cores) before every long run, 5 rounds (block order reversed in even rounds), long runs >= ~10 s; one short run each;
# geometry.calibrate uses long - short. Spread rule: (max - min)/median of the long rounds <= 5 % per block, else 5 new rounds once
# (the re-time stands), else the block is excluded from the fit and disclosed; < 7 of 9 blocks left = not calibrated.
R=$HOME/bespoke-solvers; cd $R || exit 1
set -u
M=aniruddh-lab-12900k-4; O=$R/results/v11bcal-m4; ROUNDS=5; MAINC=f2e2835a
[ -d $O ] && [ ! -d $O-stopped542 ] && mv $O $O-stopped542   # job 542's partial output (stopped, runs too short), kept aside
mkdir -p $O/grids; : > $O/commit.txt
echo "== start $(date -u +%FT%TZ) load $(cut -d' ' -f1-3 /proc/loadavg)"
git fetch -q -f results/v11b.bundle refs/remotes/origin/main:refs/bundles/v11bmain 2>&1 | tail -n 1
n=v11bmain
[ -d results/wt-$n ] || git worktree add -q --detach results/wt-$n refs/bundles/$n
git -C results/wt-$n checkout -q -f --detach refs/bundles/$n && git -C results/wt-$n clean -q -fd solvers bench
case "$(git -C results/wt-$n rev-parse HEAD)" in $MAINC*) ;; *) echo "wt-$n is not at $MAINC"; exit 1 ;; esac
git -C results/wt-$n log --oneline -1 | cut -c1-110 | sed "s/^/$n: /" | tee -a $O/commit.txt
B=$R/results/build-$n; rm -rf $B
cmake -S results/wt-$n/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release > $O/build.log 2>&1 \
  && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -n 20 $O/build.log; exit 1; }
W=$R/results/wt-$n
make -C $W/bench/mpicount > /dev/null 2>&1 || { echo "mpicount build failed"; exit 1; }
cp $R/results/v11b/543-X-v11bcal-m4.sh $O/ 2>/dev/null || true
PIN="--bind-to core --map-by core"
V9="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed --set momentum.reciprocal=true --set projection.reciprocal=true --set momentum.tendency_fp32=true --set momentum.fused_stage=true"
COMMON="-init laminar --set time.cfl=1.0 -save 1000000000 -stats 1000000000 -log 1000000000 -warmup 5"
mk() { python3 $W/solvers/channel395/tools/make_grid.py --nx $2 --ny 50 --nz $3 --lx $(python3 -c "print($2/15)") --lz $(python3 -c "print($3*2/48)") -o $O/grids/$1.dat > /dev/null || exit 1; }
mk b8 16 16; mk b12 24 24; mk b16 32 32; mk b32 64 64; mk b36 72 72; mk b48 96 96; mk b64 128 128; mk b96 192 192; mk d1x16 240 192
md5sum $O/grids/*.dat > $O/grids.md5
spec() {  # name -> "grid px pz long short": long ~12 s from job 542's round-1 per-step times (542 was stopped: its long runs were
          # 7.4-9.6 s, short of the pre-registered >= 10 s; v9 is faster than job 385 x 0.85 assumed), short as job 385
  case $1 in
    b8) echo "b8.dat 2 2 13600 385";;   b12) echo "b12.dat 2 2 8200 310";;  b16) echo "b16.dat 2 2 5600 235";;
    b32) echo "b32.dat 2 2 1800 85";;   b36) echo "b36.dat 2 2 1500 85";;   b48) echo "b48.dat 2 2 800 55";;
    b64) echo "b64.dat 2 2 420 45";;    b96) echo "b96.dat 2 2 160 30";;    d1x16) echo "d1x16.dat 2 2 130 30";;
  esac; }
PRE="PRE_BURN=60 BURN_BIN=$B/ch395 PIN='$PIN' bash bench/pre_burn.sh {np} 4"
one() {  # name kind round
  set -- $1 $2 $3 $(spec $1); local n=$1 k=$2 r=$3 g=$4 px=$5 pz=$6 st pre=()
  [ $k = long ] && { st=$7; pre=(--pre-repeat "$PRE"); } || st=$8
  python3 bench/run_scaling.py --mpicount --machine $M --slug v11bcal-$n-$k-r$r --np 4 --threads 1 --repeats 1 --outdir $O/main/$n-$k-r$r \
    "${pre[@]}" --question "v11b calibration block: $n ($g, px $px pz $pz, Ny 50, 60x50x48 box spacing), np 4, $k, v9 keys, setarch -R" \
    --cmd "setarch x86_64 -R mpirun -n {np} $PIN $B/channel395 -grid $O/grids/$g $COMMON $V9 --set run.px=$px --set run.dims=1,$pz -steps $st -out {out}" 2>&1 | tail -n 1; }
spread() {  # blocks rounds... -> prints "name spread%" from the long records of the given rounds
  python3 - "$O" "$@" <<'PY'
import json, sys
O, blocks, rounds = sys.argv[1], sys.argv[2].split(), sys.argv[3].split()
for n in blocks:
    t = [json.load(open(f"{O}/main/{n}-long-r{r}/record/record.json"))["points"][0]["median_time_per_step_s"] for r in rounds]
    t.sort(); med = t[len(t) // 2]
    print(n, f"{100 * (t[-1] - t[0]) / med:.2f}", " ".join(f"{x * 1e3:.3f}" for x in t))
PY
}
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
cd $W
waitidle || { echo "not idle within 30 min"; exit 3; }
k1=$(date -u +%FT%TZ)
ALL="b8 b12 b16 b32 b36 b48 b64 b96 d1x16"; REV="d1x16 b96 b64 b48 b36 b32 b16 b12 b8"
for r in $(seq $ROUNDS); do
  if [ $((r % 2)) = 1 ]; then L=$ALL; else L=$REV; fi
  for n in $L; do one $n long $r; done
done
spread "$ALL" "1 2 3 4 5" | tee $O/spread-main.txt
RT=$(awk '$2 > 5.0 {print $1}' $O/spread-main.txt | tr '\n' ' ')
if [ -n "$RT" ]; then
  echo "re-time (5 new rounds, the re-time stands): $RT"
  for r in 6 7 8 9 10; do
    if [ $((r % 2)) = 0 ]; then L=$RT; else L=$(echo $RT | tr ' ' '\n' | tac | tr '\n' ' '); fi
    for n in $L; do one $n long $r; done
  done
  spread "$RT" "6 7 8 9 10" | tee $O/spread-retime.txt
fi
for n in $ALL; do one $n short 1; done
k2=$(date -u +%FT%TZ); sleep 65
[ -x $R/results/queue/clocks.sh ] && $R/results/queue/clocks.sh $k1 $k2 $O/*/*/record
echo "== end $(date -u +%FT%TZ) load $(cut -d' ' -f1-3 /proc/loadavg)"
