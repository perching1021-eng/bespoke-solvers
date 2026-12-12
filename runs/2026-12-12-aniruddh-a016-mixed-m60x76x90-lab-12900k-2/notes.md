# Run: a016-mixed-m60x76x90-lab-12900k-2 (A-016: mixed-precision multigrid cycles, tests and $F$)

**Question:** with each cycle's correction solved in FP32 (smoother, transfers, halos, agglomeration) from the FP64 residual, and added in
FP64 (`poisson.mg_precision=mixed`), is the solver still correct, and how much lower is $F$ at the operating point (2 fixed V(2,1)
cycles)? Card prediction: $F$ ≈ 0.75–0.90, if the smoother is memory-bound.

**Setup:** `aniruddh-lab-12900k-2` (lab-2), queue job 318c-X (`job-318c-m2.sh`, `job-318c.log`), branch `aniruddh/A-016-mg-mixed` at 6db762f
(cmake Release, warnings as errors: 0 warnings, `build.log`).
- (1) Full ctest (`ctest.log`).
- (2) `test_mg 60x76x90 bench` at np 1 and 5: test 3c and cold solves.
- (3) Real runs, the same design as `a017-shapes-m60x76x90-lab-12900k-2`. 60x76x90 from the scorecard restart, `time.cfl 1`, np 5
  (1 x 1 x 5, one rank per P-core), 300 steps (20 warm-up), 3 interleaved repeats of FFT, FP64 and mixed, each at 2 fixed V(2,1)
  cycles. One 100-step residual run each (`mg_tol 1e-14`, cap 2). `summ.py` → `summary.md`.

**Result:**
- **Correct.** ctest 12/12 passed, and every multigrid layout test is unchanged (factor 0.113 / 0.132, layout independence ≤ 2.2e-16,
  mg vs FFT ≤ 5.6e-15). Test 3c, at np 1 and 5:
  - mixed to $10^{-11}$ reaches the FFT solution (3.0e-9 relative) in 12 cycles, at 0.113 per cycle, the same as FP64;
  - 2 fixed mixed cycles equal FP64's to 3.6e-7 relative;
  - the result is layout independent (0 difference between 1 and 5 ranks).
- **$F$ in real runs** (np 5; FFT 28.0 ms per step, 2.71 ms per solve):

| precision | $F$ mean (min–max of 3) | ms / step | relative residual | max $\lvert\nabla\cdot U\rvert$ | halo bytes / step (rank 0) |
|---|---|---|---|---|---|
| FP64 | 1.301 (1.290–1.322) | 29.93 | 5.80e-3 | 1.36e-4 | 11.84 MB |
| **mixed** | **1.228** (1.212–1.243) | **28.84** | 5.80e-3 | 1.36e-4 | **7.22 MB** |

  - $F$ is 5.6 % lower, beyond the repeat spread, and the time per step is 3.6 % lower. The residual and the divergence are the same to
    the digits shown.
  - The multigrid's halo bytes halve. The step's total falls 39 %, because the explicit terms' halos stay FP64. Messages rise from 424
    to 430 per step: one FP64 exchange per solve for the residual of the second cycle.
  - Cold bench, V(2,1) to $10^{-3}$: 12.10 vs 12.55 ms at np 1 (−3.6 %), 2.87 vs 3.09 ms at np 5 (−7 %).
- **The prediction missed: measured $F$ 1.23 against the predicted 0.75–0.90.** The smoother is not bandwidth-bound at these block sizes.
  - At np 5 a rank's field is 60 × 76 × 18 × 8 B = 0.66 MB, so the hierarchy stays in L2 and L3, and halving the bytes buys little.
  - In the red-black line sweeps, a colour is every second $i$ (stride 2), which limits vectorisation. FP32 gains only where the arithmetic
    gets wider vectors.
  - At the target scale the blocks per rank are as small or smaller, so the same holds there. The halo bytes (−39 %) count only where the
    network is the bound, which the v4 projection is not.

**Conclusion:** keep `mixed` as an option (default `double`). It is correct and cheaper, but only by 4 % per step here, and adopting it
would mean re-running scorecard v3 plus a shift test. Not adopted for v3. The lever it points to is the smoother's layout: colours stored
apart (unit stride), so both precisions vectorise. With that, FP32 would double the useful vector width.

**Caveats:** one machine, np 5, 280 measured steps per run, 3 repeats. Single-solve residuals.
