# Run: a012-mg-round3-m60x76x90-lab-12900k-2 (A-012: multigrid cost factor F in real runs, final algorithm)

**Question:** with the round-3 PoissonMG (coarsening by 2 or 3 only, exact separable-DFT coarsest solve, V(2,1)), what does a
Poisson solve cost against the FFT direct solve in real runs, per tolerance and initial guess? Is the code correct on 1–6 ranks?

**Setup:**
- Build 7fbd701 (branch `aniruddh/A-012-mg-prototype`; at np 1 and np 5 on 60x76x90 its hierarchy and arithmetic equal c8fda9c's, whose
  only later change is the factor-5/7 fallback for coarsest grids > 64 x-z cells), `aniruddh-lab-12900k-2` (lab-2), queue job 272-X.
- (1) `tests/run_tests.sh mg`; (2) `test_mg bench` on 60x76x90 at np 1 and 5 (cold solves of a random compatible rhs to 1e-3 and 1e-6);
  (3) 300-step runs (20 warm-up) from the scorecard restart (o009 s1), 60x76x90, `time.cfl 1`, `all`, process grid 1 x 1 x np for both
  solvers, np 1 and 5, `--bind-to core --map-by core` (one rank per P-core), `OMP_NUM_THREADS=1`: FFT; MG with `poisson.mg_guess`
  zero / scaled at `poisson.mg_tol` 1e-1 / 1e-2 and with fixed 1 / 2 / 3 cycles (`mg_tol 0`, `mg_max_cycles` n).
- $F$ = MG `poisson_solve` timer / FFT `poisson_solve` timer at the same np (the solve alone: rhs assembly and correction excluded).

**Result** (`summary.md`, from `results/a012-summ.py`; per-run `runs/*-run.json`, `runs/*-log.txt`):

| setting (guess zero) | cycles / solve | $F$ np 1 | $F$ np 5 | ms / step np 1 (FFT 98.5) | ms / step np 5 (FFT 27.8) | max $\lvert\nabla\cdot u\rvert$ |
|---|---|---|---|---|---|---|
| tol 1e-1 | 1.00 | **0.79** | **0.85** | 92.3 | 25.6 | 1.5e-3 |
| tol 1e-2 | 2.00 | 1.46 | 1.40 | 110.5 | 30.4 | 1.4e-4 |
| fixed 1 | 1 | 0.72 | 0.81 | 90.1 | 25.1 | 1.5e-3 |
| fixed 2 | 2 | 1.33 | 1.32 | 106.9 | 29.7 | 1.4e-4 |
| fixed 3 | 3 | 1.94 | 1.88 | 123.2 | 35.0 | 1.3e-5 |

- Guess `scaled` (previous stage's increment times $a_\text{s}\Delta t$ ratio) is worse: tol 1e-1 takes 1.67 cycles ($F$ 1.24 / 1.29),
  fixed 1 leaves 9× the divergence (1.3e-2). **Default `zero` kept.**
- At tol 1e-1 one V(2,1) cycle always meets the tolerance (relative residual 4.5e-2). With one cycle, tol mode and fixed mode make the
  same number of reductions (one `gSumN` per solve: 10.1 allreduces per step at np 5 for both); tol mode adds one per extra cycle.
- No all-to-all with MG (0 per step against 12 for FFT).
- Bench (cold, random rhs; `job.log`): np 1, V(2,1) to 1e-3 in 2 cycles, $F$ 1.55; to 1e-6 in 5 cycles, $F$ 3.74; asymptotic factor
  0.048 per cycle. Real-run rhs need fewer cycles than random rhs.
- Tests: m2-mg-1/2/3 and mg90-1/5 pass (convergence factors 0.11–0.22); m2-mg-6 fails at this build (0.527 with z blocks of 5),
  fixed in 8a3f66a (fallback to factor 5/7) and c8fda9c (threshold < 0.6).

**Caveats:** single machine (12900K P-cores); 280 measured steps per run, one run per setting (no repeats), so differences
below a few per cent (e.g. tol 1e-1 against fixed 1) are not resolved. Accuracy at matched tolerance is a separate record (A-012 d1).
