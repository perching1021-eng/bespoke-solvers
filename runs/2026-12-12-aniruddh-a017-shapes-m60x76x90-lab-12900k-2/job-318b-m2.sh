#!/usr/bin/env bash
# A-017 cycle-shape scan (config only) on the A-015 build (9ac6742, the worktree of jobs 318/319). 60x76x90 from the scorecard restart,
# time.cfl 1, np 5 (1 x 1 x 5, one rank per P-core), guess zero. Timing: 300 steps (20 warm-up), mg_tol 0, 3 interleaved repeats of FFT and
# each shape. Residual: one 100-step run per shape at mg_tol 1e-14 with the same cap (every solve runs its cycles and reports the residual).
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
O=$R/results/a017-shapes; mkdir -p $O; PIN="--bind-to core --map-by core"
W=$R/results/wt-a015; B=$R/results/build-a017
git -C $W log --oneline -1 | tee $O/commit.txt
cmake -S $W/solvers/channel395 -B $B -DCMAKE_BUILD_TYPE=Release > $O/build.log 2>&1 && cmake --build $B -j 16 >> $O/build.log 2>&1 || { echo "build failed"; tail -30 $O/build.log; exit 1; }
G=$R/results/o016/in/grid-60x76x90.dat; RS=$R/results/o016/in/restart.bin
ls -l $G $RS || exit 1
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
run() { # name steps extra...
  local n=$1 st=$2; shift 2
  OMP_NUM_THREADS=1 mpirun -n 5 $PIN $B/channel395 -grid $G --set time.cfl=1.0 --set run.dims=1,5 -init restart:$RS \
    -steps $st -warmup 20 -stats 1000000000 -log 50 -save 100000000 -out $O/$n "$@" > $O/$n.stdout 2>&1
  echo "$n rc=$? $(date -u +%T)"
}
MG="--set poisson.solver=mg --set poisson.mg_guess=zero"
shape() { case $1 in
  v21x2) echo "--set poisson.mg_cycle=v --set poisson.mg_pre=2 --set poisson.mg_post=1 --set poisson.mg_max_cycles=2";;
  v11x2) echo "--set poisson.mg_cycle=v --set poisson.mg_pre=1 --set poisson.mg_post=1 --set poisson.mg_max_cycles=2";;
  v12x2) echo "--set poisson.mg_cycle=v --set poisson.mg_pre=1 --set poisson.mg_post=2 --set poisson.mg_max_cycles=2";;
  w11x1) echo "--set poisson.mg_cycle=w --set poisson.mg_pre=1 --set poisson.mg_post=1 --set poisson.mg_max_cycles=1";;
  w21x1) echo "--set poisson.mg_cycle=w --set poisson.mg_pre=2 --set poisson.mg_post=1 --set poisson.mg_max_cycles=1";;
  v21x1) echo "--set poisson.mg_cycle=v --set poisson.mg_pre=2 --set poisson.mg_post=1 --set poisson.mg_max_cycles=1";;
esac; }
SHAPES="v21x2 v11x2 v12x2 w11x1 w21x1 v21x1"
waitidle; echo "== timing start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg)"
for r in 1 2 3; do
  run fft-r$r 300
  for s in $SHAPES; do run $s-r$r 300 $MG $(shape $s) --set poisson.mg_tol=0; done
done
echo "== residual runs $(date -u +%FT%TZ)"
for s in $SHAPES; do run $s-res 100 $MG $(shape $s) --set poisson.mg_tol=1e-14; done
for d in $O/*/; do [ -f $d/run.json ] && python3 -c "import json,sys; j=json.load(open(sys.argv[1]+'/run.json')); m=j['results']; t=j['timers']; ps=t.get('poisson_solve',{}); ps=ps.get('max') if isinstance(ps,dict) else ps; print(sys.argv[1].rstrip('/').split('/')[-1], m.get('time_per_step_s'), ps, m.get('mg_cycles_per_solve'), m.get('mg_last_residual'))" $d; done
echo "end $(date -u +%FT%TZ)"
