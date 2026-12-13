#!/usr/bin/env bash
# Resubmit of 331 (it failed: run_scaling needs --parser openfoam for pimpleFoam). O-018 / v8c caveat (a) (orch 02:34Z, "cheap symmetric check, not blocking"): pimpleFoam calibration points at the cells per rank of the
# strong 1e4 and 1e5 projection points. pimpleFoam's calibration (scorecard v2, d1 o014comm: stock / x4 / x16 at np 4 = 15k / 60k / 240k
# cells per rank) is picked by nearest log n: 1e4 ranks (1e5 pimpleFoam cells per rank) takes x4's 60k, 1e5 ranks (1e4 per rank) takes
# stock's 15k. New points, same recipe as o014comm (run_scaling --mpicount, run_baseline.sh, long + short, pinned, 1 thread):
#   b23  SIZE=2x3 (360k cells), np 4 -> 90k per rank   (the 1e4 point)       long 35, short 12 steps
#   s6   SIZE=stock (60k),     np 6 -> 10k per rank   (the 1e5 point)       long 150, short 35 steps
#   x4c  SIZE=x4 (240k),       np 4 -> 60k per rank   (control: o014comm's x4 point, same machine, 2 days later) long 45, short 15
# 3 interleaved rounds (order reversed in even rounds); the analysis takes per-round c_cell and their median.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
M=aniruddh-lab-12900k; O=results/ofcal2-d1; ROUNDS=3
W=$R/results/wt-a025
PIN="--bind-to core --map-by core"
mkdir -p $O; git -C $W log --oneline -1 | tee $O/commit.txt; cp $R/results/a025/jobs/332-X-ofcal-d1.sh $O/ 2>/dev/null
make -C $W/bench/mpicount > $R/$O/mpicount-build.log 2>&1 || { echo "mpicount build failed"; exit 1; }
spec() {  # name -> "SIZE np long short"
  case $1 in
    b23) echo "2x3 4 35 12";; s6) echo "stock 6 150 35";; x4c) echo "x4 4 45 15";;
  esac; }
one() {  # name kind round
  set -- $1 $2 $3 $(spec $1); local n=$1 k=$2 r=$3 sz=$4 np=$5 st
  [ $k = long ] && st=$6 || st=$7
  python3 bench/run_scaling.py --mpicount --machine $M --slug ofcal-$n-$k-r$r --np $np --threads 1 --repeats 1 --parser openfoam --outdir $R/$O/$n-$k-r$r \
    --question "v8c caveat (a): pimpleFoam calibration point $n (SIZE $sz, np $np), $k" \
    --cmd "SIZE=$sz MPIRUN_FLAGS='$PIN' cases/channel395/openfoam/run_baseline.sh {np} $st ofcal-$n" 2>&1 | tail -n 1; }
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
cd $W
waitidle || exit 3
k1=$(date -u +%FT%TZ)
for r in $(seq $ROUNDS); do
  if [ $((r % 2)) = 1 ]; then L="b23 s6 x4c"; else L="x4c s6 b23"; fi
  for n in $L; do one $n long $r; one $n short $r; done
done
k2=$(date -u +%FT%TZ); sleep 65
$R/results/queue/clocks.sh $k1 $k2 $R/$O/*/record
echo "end $(date -u +%FT%TZ)"
