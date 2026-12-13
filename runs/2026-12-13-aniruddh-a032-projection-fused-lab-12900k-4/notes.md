# Run: a032-projection-fused-lab-12900k-4 (A-032: the projection in fewer passes over memory, bitwise identical)

**Question:** outside the solver, the projection's full-array FP64 passes are bandwidth-bound. At x16 np 4, `poisson` − `poisson_solve` is
16 % of the step and costs 48 ns/cell at np 4 against 16 at np 1 (`a031-residual-restrict-lab-12900k-4`). Does removing three passes cut
it as predicted? The three passes:
1. With multigrid, the divergence is computed row by row straight into the solver's rhs, via `PoissonMG::solve(RowFn)`; no `div_` array
   is written and read back.
2. `p += phi` on the interior rides on the velocity-correction loop.
3. The flow-rate bulk is summed in the correction loop, in `bulk()`'s order, so `bulk()`'s pass over $u$ goes.

Pre-registered in A-032, before any timing: x16 np 4 `poisson` −4 to −8 %, step −1.5 to −3.5 %; x16 np 1 step −0.5 to −2 %; x4 np 4 −1 to
−3 %; stock np 4 −0 to −2 %.

**Setup:**
- Lab-4 job 182 (`182-X-a032-m4.sh` in `results/a025/jobs/`, log `job-182.log`). Build: branch `aniruddh/A-032-projection-fused` e7e6db4
  (`commit.txt`; off main 4750e93, before A-030 merged), `-Werror`.
- ctest 12/12 pass (`ctest.log`). The new block in `restart_test.sh` checks fused == separate passes bitwise after 12 steps, for FFT,
  multigrid, and multigrid with `time.pressure_stages=last`, on 1 and 4 ranks: 6/6 PASS (`LastTest.log`).
- One binary: T0 = `poisson.projection_fused=false` (the separate passes, as main), T1 = `true` (default).
- **Identity:** `restart.bin` after 100 steps from the scorecard restart (60x76x90), key off vs on, on 7 paths:
  - mg, fixed 2 mixed cycles, np 1 and np 4;
  - mg FP64, np 4;
  - mg tol 1e-2, np 1;
  - mg warm guess, np 1;
  - FFT, np 4;
  - mg with `time.pressure_stages=last` and the `previous` guess, np 4.
- **Timing:** T0/T1 interleaved × 3, from laminar, timers off, v5's grids and node α/β (5e-7 s, 4.7e-10 s/B), `--bind-to core`,
  `OMP_NUM_THREADS=1`, multigrid fixed 2 mixed cycles. Points:
  - x16 np 4: 60 steps, 10 warm-up;
  - x16 np 1: 40 / 5;
  - x4 np 4: 150 / 10;
  - stock np 4: 400 / 20.

**Result:**
- Identity: **IDENTICAL on all 7 paths**.
- Timing (median of 3; spread = (max − min)/median; per step, max over ranks):

| point | T0 ms/step (spread) | T1 ms/step (spread) | step T1/T0 | `poisson` T0 → T1 ms | `poisson` T1/T0 | `poisson_solve` T0 → T1 ms |
|---|---|---|---|---|---|---|
| x16 np 4 | 544.65 (0.3 %) | 524.29 (0.1 %) | **0.963** | 320.4 → 304.6 | 0.951 | 241.1 → 249.9 |
| x16 np 1 | 1128.28 (0.3 %) | 1102.94 (0.1 %) | 0.978 | 503.9 → 489.3 | 0.971 | 395.7 → 412.4 |
| x4 np 4 | 125.84 (0.2 %) | 121.48 (0.2 %) | 0.965 | 72.2 → 69.1 | 0.957 | 52.6 → 54.1 |
| stock np 4 | 32.31 (0.3 %) | 31.25 (0.4 %) | 0.967 | 19.0 → 18.3 | 0.963 | 15.0 → 15.0 |

- `poisson_solve` rises with T1 because the divergence is now computed inside the solver's copy loop. `poisson` holds the whole projection
  either way.
- The step falls by more than `poisson` does: at x16 np 4, −20.4 ms against −15.8 ms. The difference is `bulk()`'s pass, which sat outside
  every timer.
  - The untimed rest of the step (the flow-rate shift and bulk) went from 14.0 to 9.2 ms/step at x16 np 4.
  - What is left there is the shift itself, `U[0] += shift` over the whole array, 3 times per step.
- `momentum` is unchanged (159.8 ms at x16 np 4).

**Reading:**
- **Adopted** by A-032's rule: identity on every path, and x16 np 4 −3.7 % with spreads ≤ 0.3 %.
- **Above the predicted range at three of four points:** x16 np 4 −3.7 % (predicted −1.5 to −3.5 %), x16 np 1 −2.2 % (−0.5 to −2 %),
  x4 −3.5 % (−1 to −3 %), stock −3.3 % (−0 to −2 %). `poisson` at x16 np 4 is inside its range (−4.9 %, predicted −4 to −8 %). What the
  prediction missed:
  1. **The bulk pass.** I took it to be bound by its serial sum chain, so fusing it would save little. It cost 1.6 ms per projection at
     x16 np 4, and the fused sum hides most of it behind the correction loop's memory traffic.
  2. **The in-cache points.** I predicted about 0 at stock. The FP64 working set of the projection is about 6 arrays × 0.8 MB per rank,
     more than the cache share of 4 ranks. So at stock these passes are also memory traffic, not cache hits.
- These are component effects at fixed grids, not a scorecard speedup. Scorecard v5 stays the headline until a new scorecard is run.
- **Next on this path:** the flow-rate shift, `U[0] += shift` (16 B/cell, 3 times per step, about 9 ms/step at x16 np 4). It cannot be
  bitwise: the shift is known only after the bulk all-reduce, and every later consumer reads the shifted $u$. A non-bitwise variant could
  add the shift in the next stage's RK update instead, but would need ADR-0003's gate.
