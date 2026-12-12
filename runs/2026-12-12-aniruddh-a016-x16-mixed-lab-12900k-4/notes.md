# Run: a016-x16-mixed-lab-12900k-4 (A-016 follow-up: FP32 multigrid cycles at x16, out of cache)

**What:** queue job 162 on `aniruddh-lab-12900k-4` (lab-4). Script `162-X-a016-x16-m4.sh`, log `job-162.log`.
- Build `results/build-perf-a021b`: 5ed565b, the solver tree of main b02603a (`commit.txt`).
- x16 mesh 240x76x360 (6.57 M cells), from laminar, 60 steps with 5 warm-up (as in the perf series).
- Interleaved x 3: FFT, multigrid FP64 (`dbl`) and multigrid mixed (`mix`, `poisson.mg_precision=mixed`, from #77). Multigrid runs use
  2 fixed V(2,1) cycles (the ADR-0009 operating point).
- np 4 (`run.dims auto`: 2x1x2 for mg, 1x1x4 for FFT) and np 1. P-cores pinned.
- One run each of `dbl` and `mix` with `poisson.mg_timers=1` at np 4 (`n4-*-t`).

**Result** (`tab.md` from `tab.py`; medians of 3, max over ranks, ms/step):

| np | variant | step | `poisson_solve` |
|---|---|---|---|
| 1 | dbl | 1697.1 | 550.5 |
| 1 | mix | 1554.5 (−8.4 %) | 414.2 (−24.8 %) |
| 4 | fft | 651.5 | 247.8 |
| 4 | dbl | 845.1 | 439.6 ($F$ = 1.77) |
| 4 | mix | 677.5 (−19.8 %) | 272.3 (−38.1 %, $F$ = 1.10) |

- **The solve scales from np 1 to np 4** by 1.25× in FP64 and 1.52× mixed.
- **Kernel split at np 4, FP64 → mixed** (s over 181 solves, `n4-*-t`):
  - smooth 14.48 → 6.00;
  - prolong 2.43 → 0.97;
  - restrict 2.48 → 1.27;
  - residual 3.34 → 2.21;
  - ghosts 1.43 → 1.33;
  - other 2.25 → 4.51 (the FP64 residual and the FP32 ↔ FP64 conversions);
  - total 26.4 → 16.3.
- **Halo bytes per step**, rank 0: 56.4 → 33.4 MB.
- **Accuracy:** the logged $\max|\nabla\cdot U|$ and rms divergence at steps 40 and 60 are identical between `dbl` and `mix` to the 3
  printed digits ($5.44\times10^{-5}$, $5.69\times10^{-6}$ at step 60). The trajectories are not compared bitwise; mixed rounds differently.

**Reading:**
- At x16 (1.6 M cells per rank at np 4, far out of cache) the FP64 solve is **DRAM-bound**:
  - smoothing is 2.4× faster in FP32 (half the bytes, twice the SIMD lanes);
  - the FP64 solve gains only 1.25× from 4 cores.
- That reverses A-016's verdict on the stock mesh ("in-cache levels, little to gain", `a016-mixed-m60x76x90-lab-12900k-2`: −5.6 % solve
  at np 5), which held only because the stock mesh fits in cache.
- A full cluster node with every core busy shares DRAM bandwidth the same way. So this out-of-cache regime is the relevant one wherever
  ranks hold large blocks. That is an inference, not measured on a cluster.
- At x16 np 4 the multigrid step is 1.30× the FFT step in FP64 and 1.04× in mixed.

**Caveats:**
- One desktop.
- Accuracy against the DNS with `mixed` has not been run (A-016 checked the residual and divergence only, on the stock mesh).
- The scorecard v3 timing (job 325) is FP64 by the advance choice, so this does not change v3.
