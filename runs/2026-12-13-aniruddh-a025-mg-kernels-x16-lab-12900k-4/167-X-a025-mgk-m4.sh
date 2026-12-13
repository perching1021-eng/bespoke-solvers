#!/usr/bin/env bash
# A-025 follow-up (diagnosis, not timed for a claim): per-kernel multigrid split (poisson.mg_timers) out of cache, x16 (60x76x90 per box)
# at np 4 (grid auto = 2x1x2) and np 1, mixed and double, on the candidate a43b709 built by job 166 (results/build-a025). 3 repeats each,
# 60 steps from laminar, 10 warm-up. Which kernel to attack next now that the solve is mixed (A-020 split was in cache, np 5).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a025mgk; mkdir -p $O; B=$R/results/build-a025; W=$R/results/wt-a025
git -C $W log --oneline -1 | tee $O/commit.txt
G=$W/results/bench/perf-aniruddh-lab-12900k-4-m60x76x90-mgf2m/grids/ours-x16.dat
[ -f $G ] || { echo "grid missing: $G"; exit 1; }
md5sum $G > $O/in.md5
for i in $(seq 40); do awk '{exit !($1 < 1.0)}' /proc/loadavg && break; sleep 30; done
echo "== start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
KEYS="--set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_timers=true"
for r in 1 2 3; do for np in 4 1; do for pr in mixed double; do n=x16-n$np-$pr-r$r
  OMP_NUM_THREADS=1 mpirun -n $np --bind-to core --map-by core $B/channel395 -grid $G -init laminar --set time.cfl=1.0 --set run.dims=auto \
    $KEYS --set poisson.mg_precision=$pr -steps 60 -warmup 10 -stats 1000000000 -log 1000000000 -save 1000000000 -out $O/$n > $O/$n.stdout 2>&1
  echo "$n rc=$? $(date -u +%T)"; done; done; done
echo "end $(date -u +%FT%TZ)"
