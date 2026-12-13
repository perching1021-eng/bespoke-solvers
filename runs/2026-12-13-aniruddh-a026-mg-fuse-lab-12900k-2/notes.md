# Run: a026-mg-fuse-lab-12900k-2 (A-026: fuse the mixed multigrid outer loop's passes; bitwise identical)

**Question:** `other` (`PoissonMG::solve` outside the V-cycle) is 26 % of the mixed solve at x16 np 4
(`a025-mg-kernels-x16-lab-12900k-4`). Does fusing its full-array passes, with unchanged arithmetic, cut it as predicted (~40 % of
`other`, ~10 % of the solve, ~4 % of the step)?

**Setup:** lab-2 queue job 342 (`342-X-a026-m2.sh`, `job-342.log`; moved from lab-4's 169).
- **B** = branch `aniruddh/A-026-mg-mixed-fuse` 7da2b77 (`commit.txt`), `-Werror`, ctest 12/12 (`ctest.log`).
- **A** = lab-2's `results/build-a025` (candidate a43b709; `solvers/` tree identical to main 665ced3).
- **Identity:** `restart.bin` after 100 steps from the scorecard restart (60x76x90, `run.dims auto`), A against B, on six paths:
  - fixed 2 cycles mixed, np 1 and np 4;
  - fixed 1 cycle mixed (the last cycle is also the first);
  - `mg_tol 1e-2` mixed (residual checks, no deferred update);
  - warm guess (`mg_guess previous`, FP64 $\phi$ kept);
  - FP64 control, np 4.
- **Timing:** A and B interleaved × 3 from laminar at the ADR-0009 operating point (2 fixed V(2,1) cycles, mixed by default), timers off:
  - x16 np 4 (2x1x2) and np 1, 60 steps, 10 warm-up;
  - stock np 5, 300 steps, 20 warm-up.
  - Then one A and one B x16 np 4 run with `poisson.mg_timers` for the kernel split.

**Result:**
- **Identity:** `restart.bin` is **IDENTICAL** on all six paths.
- **Timing** (medians of 3; `poisson_solve` and `step` are the timers' max over ranks, summed over the run; spreads in brackets):

| case | time per step A → B | `poisson_solve` A → B | change: solve / step |
|---|---|---|---|
| x16 np 4 | 575.9 (0.2 %) → 545.5 (0.2 %) ms | 13.57 → 12.09 s | **−10.9 % / −5.3 %** |
| x16 np 1 | 1156 (0.1 %) → 1130 (0.2 %) ms | 21.25 → 19.92 s | −6.2 % / −2.2 % |
| stock np 5 | 20.45 (0.5 %) → 20.02 (0.6 %) ms | 2.023 → 1.951 s | −3.6 % / −2.1 % |

- **Kernel split** at x16 np 4 (one run each; s over the run): `other` **4.55 → 2.75** (−40 %). Smooth 6.32 / 6.34, residual 2.29 /
  2.33, ghosts 0.86 / 0.88, prolong 1.56 / 1.55 and restrict 1.38 / 1.37 are unchanged. Solve 16.35 → 14.59 s.

**Conclusion:**
- The measured gain matches the prediction: 40 % of `other`, 10.9 % of the solve and 5.3 % of the step at x16 np 4, with bitwise
  identical results.
- It is smaller in cache (stock np 5: −2.1 % step), where the removed passes are cheaper.
- Adopt (code PR; orch reviews).
- **Caveat:** one desktop (lab-2). A is the candidate build, whose solvers tree is identical to main 665ced3.
