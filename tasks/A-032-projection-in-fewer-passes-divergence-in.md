---
id: A-032
title: Projection in fewer passes: divergence into the multigrid rhs, p += phi in the correction loop, bulk summed there; bitwise identical
status: done
owner: aniruddh
phase: pp1d
module: solvers/channel395/src/case
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

**Card / row:** `kb/shortlist.md`, "Multigrid route" section, row "projection passes" (our idea), in its bitwise form. The non-bitwise part
of that row (sum the bulk in the RK update and overlap its all-reduce with the solve) is not in this task.

**Bound and evidence:** bytes. At x16 np 4 (`a031-residual-restrict-lab-12900k-4`, T2):
- `poisson` − `poisson_solve` = 79.5 ms/step, 16 % of the step.
- It costs 48 ns/cell/step at np 4 against 16 at np 1, three times as much per cell with 4 ranks on the bus, so it is bandwidth-bound.
- At the target a many-core socket gives each core less DRAM bandwidth, so bytes per cell matter at least as much there (rule 10).

**The one change (e7e6db4, branch `aniruddh/A-032-projection-fused`, off main):** key `poisson.projection_fused`, default true. Same
arithmetic, so bitwise identical:
1. With multigrid, the divergence is computed row by row straight into the solver's FP64 rhs: a new `PoissonMG::solve(RowFn, ...)`
   overload. No `div_` array is written and read back: −16 B/cell per projection.
2. `p += phi` on the interior is done in the velocity-correction loop, which already reads $\phi$ (ghost cells in a thin loop): −8 B/cell.
3. With flow-rate forcing, the bulk is summed in the correction loop, row by row in `bulk()`'s order, so `bulk()`'s pass over $u$ goes.
   Its serial sum chain remains, so the saving is small.

**Prediction (pre-registered, before any timing):** about 24 B/cell of about 176 B/cell per projection, at the bandwidth measured.
- x16 np 4: `poisson` −4 to −8 %, step −1.5 to −3.5 %.
- x16 np 1: step −0.5 to −2 %.
- x4 np 4: step −1 to −3 %.
- Stock np 4: step −0 to −2 % (its FP64 working set of about 5 MB per rank is partly in L3).

**Measurement (lab-4 job 182):**
- Build `-Werror`; ctest, including the new `restart_test.sh` block: fused == separate, bitwise, after 12 steps, for FFT / mg / mg+last on
  1 and 4 ranks.
- Identity: `restart.bin` after 100 steps from the scorecard restart, key off vs on, on 7 paths:
  - mg fixed 2 mixed cycles at np 1 and np 4;
  - FP64 at np 4;
  - tol 1e-2;
  - warm guess;
  - FFT at np 4;
  - mg with `time.pressure_stages=last` at np 4.
- Timing: T0 (`false`) / T1 (`true`) interleaved × 3 at x16 np 4 (60/10), x16 np 1 (40/5), x4 np 4 (150/10) and stock np 4 (400/20).
  v5 grids and node α/β, timers off, as A-031.

**Accuracy check:** none needed beyond bitwise identity (any difference fails the task).

**Adopted if:** identity on all paths and x16 np 4 step ≤ −1 % with spreads below the effect. **Rejected if:** any path differs, or there
is no gain beyond noise at x16 np 4.

## Notes log
- 2026-12-13 05:07 UTC aniruddh: created
- 2026-12-13 05:08 UTC aniruddh: claimed
- 2026-12-13 05:08 UTC aniruddh: lab-4 job 182 queued 05:08Z (bundle a032-m4, e7e6db4); output results/a032ab on lab-4
- 2026-12-13 05:24 UTC aniruddh: claimed -> review -- PR #107; a032-projection-fused-lab-12900k-4: x16 np4 step 0.963, IDENTICAL on 7 paths; above the predicted range at 3 of 4 points
- 2026-12-13 05:52 UTC orch: review -> done -- PR #107 merged (orch review)
