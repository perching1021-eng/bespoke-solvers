# O-017 v8 (orch 01:26Z, item 2 + 3): latency exposure of the multigrid layout, and the FFT exposure gap (v2 1.596 on d1, job 140;
# v8 0.843 on lab-4, job 168). The pairs are interleaved: per round, each config runs base (0 us) and inj (20 us) back to back, and the
# order flips every round, so drift between the runs cancels. Jobs 140 and 168 ran base x3, short, then inj x3. Long runs only
# (exposure = (t_inj - t_base) / injected per step, bench/model latency_exposure). Every run: np 4, pinned, 1 thread, mpicount.
# Needs: R, M (machine id), O (outdir), BIN (a43b709 perf build), GRID (dir of ours-{stock,x16}.dat), WIS (FFT wisdom stock np4),
# ROUNDS, and optionally BIN2 + GRID2 + WIS2 (v2's binary, 434e608) for the d1 build check.
PIN="--bind-to core --map-by core"
MG="--set run.dims=auto --set poisson.solver=mg --set poisson.mg_guess=zero --set poisson.mg_tol=0 --set poisson.mg_max_cycles=2 --set poisson.mg_precision=mixed"
COMMON="-init laminar --set time.cfl=1.0 -save 1000000000 -stats 1000000000 -log 1000000000 -warmup 5"
one() {  # tag inj reps binary grid steps extra...
  local tag=$1 inj=$2 reps=$3 bin=$4 grid=$5 steps=$6; shift 6
  python3 bench/run_scaling.py --mpicount --inject-us $inj --machine $M --slug expo-$tag --np 4 --threads 1 --repeats $reps \
    --outdir $R/$O/$tag --question "O-017 v8 latency exposure: $tag (inject $inj us), np 4" \
    --cmd "mpirun -n {np} $PIN $bin -grid $grid $COMMON $* -steps $steps -out {out}" 2>&1 | tail -n 1; }
cfg() {  # name round order(0 base first, 1 inj first)
  local n=$1 r=$2 o=$3 a b
  if [ $o = 0 ]; then a=0; b=20; else a=20; b=0; fi
  for inj in $a $b; do
    local t; [ $inj = 0 ] && t=base || t=inj
    case $n in
      fft)   one fft-$t-r$r $inj 1 $BIN $GRID/ours-stock.dat 205 --set run.dims=mpi --set poisson.fftw_plan=measure --set poisson.fftw_wisdom=$WIS ;;
      fftv2) one fftv2-$t-r$r $inj 1 $BIN2 $GRID2/ours-stock.dat 205 --set run.dims=mpi --set poisson.fftw_plan=measure --set poisson.fftw_wisdom=$WIS2 ;;
      mgs)   one mgs-$t-r$r $inj 1 $BIN $GRID/ours-stock.dat 205 $MG ;;
      mgx)   one mgx-$t-r$r $inj 1 $BIN $GRID/ours-x16.dat 60 $MG ;;
    esac
  done; }
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; return 1; }
