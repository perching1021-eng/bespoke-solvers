#!/usr/bin/env bash
# O-017 v8 calibration (orch 00:21Z): ours' comm/compute calibration records as v2's (d1 job 140: np 4, long/short pairs per size to cancel
# start-up, 20 us latency injection at stock and x16; mpicount), on the build with A-005: the perf binary of job 166 (candidate a43b709, whose
# solvers/ tree = main after #92). FFT at run.dims mpi as v2 (the model's calibration path), plus the multigrid (2 fixed V(2,1) cycles,
# run.dims auto) in both precisions, long/short at each size, for the model check. Grids from job 166.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
set -u
W=results/wt-a025; M=aniruddh-lab-12900k-4; O=results/v8comm; PIN="--bind-to core --map-by core"
P=$W/results/bench/perf-$M-m60x76x90-mgf2m; BIN=$R/results/build-perf-a025/channel395
mkdir -p $O $O/wisdom; git -C $W log --oneline -1 | tee $O/commit.txt
make -C $W/bench/mpicount > $O/mpicount-build.log 2>&1 || { echo "mpicount build failed"; exit 1; }
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
cd $W
for s in stock x4 x16; do   # FFTW wisdom per size at np 4 (untimed), so no timed run plans
  OMP_NUM_THREADS=1 mpirun -n 4 $PIN $BIN -grid ${P#$W/}/grids/ours-$s.dat -init laminar --set time.cfl=1.0 --set run.dims=mpi -save 1000000000 \
    -stats 1000000000 -log 1000000000 --set poisson.fftw_plan=measure --set poisson.fftw_wisdom=$R/$O/wisdom/ours-$s-np4.txt -steps 2 -out $R/$O/wisdom/run-$s > /dev/null 2>&1
  echo "wisdom $s rc=$?"; done
ours() {  # size steps suffix inj reps
  python3 bench/run_scaling.py --mpicount --inject-us $4 --machine $M --slug v8-ours-$1-$3-lab-12900k-4 --np 4 --threads 1 --repeats $5 \
    --outdir $R/$O/ours-$1-$3 --question "O-017 v8: per-step MPI traffic and time of our solver (A-005 build) at $1 (60x76x90 per box, FFT, run.dims mpi), np 4, inject $4 us" \
    --cmd "mpirun -n {np} $PIN $BIN -grid ${P#$W/}/grids/ours-$1.dat -init laminar --set time.cfl=1.0 --set run.dims=mpi -save 1000000000 -stats 1000000000 -log 1000000000 -warmup 5 --set poisson.fftw_plan=measure --set poisson.fftw_wisdom=$R/$O/wisdom/ours-$1-np4.txt -steps $2 -out {out}" 2>&1 | tail -n 2; }
mg() {    # size steps suffix precision reps
  python3 bench/run_scaling.py --mpicount --inject-us 0 --machine $M --slug v8-mg$4-$1-$3-lab-12900k-4 --np 4 --threads 1 --repeats $5 \
    --outdir $R/$O/mg$4-$1-$3 --question "O-017 v8: per-step MPI traffic and time of our solver (A-005 build) at $1 (60x76x90 per box), multigrid 2 fixed V(2,1) cycles, $4, run.dims auto, np 4" \
    --cmd "mpirun -n {np} $PIN $BIN -grid ${P#$W/}/grids/ours-$1.dat -init laminar --set time.cfl=1.0 --set run.dims=auto --set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=$4 -save 1000000000 -stats 1000000000 -log 1000000000 -warmup 5 -steps $2 -out {out}" 2>&1 | tail -n 2; }
waitidle || exit 3
k1=$(date -u +%FT%TZ)
ours stock 205 long 0 3; ours stock 55 short 0 1; ours stock 205 inj20-long 20 3
ours x4 125 long 0 3;    ours x4 35 short 0 1
ours x16 60 long 0 3;    ours x16 20 short 0 1;    ours x16 60 inj20-long 20 3
for pr in mixed double; do
  mg stock 205 long $pr 3; mg stock 55 short $pr 1
  mg x4 125 long $pr 3;    mg x4 35 short $pr 1
  mg x16 60 long $pr 3;    mg x16 20 short $pr 1
done
k2=$(date -u +%FT%TZ); sleep 65
$R/results/queue/clocks.sh $k1 $k2 $R/$O/*/record
echo "end $(date -u +%FT%TZ)"
