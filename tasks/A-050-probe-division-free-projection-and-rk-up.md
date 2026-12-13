---
id: A-050
title: Probe: division-free projection and RK update (projection.reciprocal, opt-in), on top of A-049: step -4..-8 % predicted
status: done
owner: aniruddh
phase: p1d
module: solvers/channel395/src/case
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

**Card:** [division-free-stencils](kb/techniques/division-free-stencils.md) ("the same pattern exists elsewhere"). It extends A-049 to the remaining per-cell divisions of a stage.

**Basis (desk, before any run; R4 C1 base run.json timers):**
- `poisson` minus `poisson_solve` is 8.9 % of the step, about 6.3 ns per cell per stage (divergence, correction, exchange).
- The RK update inside `momentum` is about 2.5 ns per cell per stage (momentum 24.5 minus the rhs's ≈ 22).
- These loops do 10 divisions per cell per stage: 4 in the divergence (/dx, /dy(j), /dz, /adt), 3 in the correction, 3 in the update. The loops carry a per-cell `if (j >= j0v_)` and may stay scalar.
- divsd costs about 4 cycles (scalar) or about 2 per element (vector), i.e. 4–8 ns per cell per stage, against the ≈ 8.8 ns measured.

**One change:** opt-in `projection.reciprocal` (default false). Per-row reciprocal coefficients replace the divisions in those three loops. Main's loops stay in the else branches, so the default path is unchanged. Rounding-level. Branch `aniruddh/A-050-reciprocal-projection` (185e83b, on top of A-049).

**Predicted:** step −4 to −8 % with both keys on, against `momentum.reciprocal` alone (C1 np 4). Probability 0.5 that it is ≥ 3 %.

**Measurement (lab-4, idle, thermal precondition):**
- Build -Werror; ctest. The new decomp tests are FFT `precip` and mg `precip recip`.
- Default vs main: bitwise.
- Timing: C1 base np 4, 1505 steps. Three variants (default, momentum only, both), ordered d r b b r d, × 3.
- Medians of `step`, `momentum` and `poisson − poisson_solve`.

**Accuracy:** 3 C1 base realisations with both keys on (noise 0.30 / 0.29 / 0.31) against R1–R5, by A-044's rule. Run only if the step gain is ≥ 3 % and A-049's accuracy passes.

**Kill:** step gain over A-049 alone < 3 % (ranges must not overlap for any claim), or the accuracy rule fires.

**Only if A-049's timing confirms the division mechanism** (momentum ≥ 25 % lower). Otherwise this is withdrawn unrun.

## Notes log
- 2026-12-13 16:27 UTC aniruddh: created
- 2026-12-13 16:27 UTC aniruddh: claimed
- 2026-12-13 16:54 UTC aniruddh: Queued 411 on lab-4 at 16:50 (A-049 timing passed); runs after 410.
- 2026-12-13 17:05 UTC aniruddh: Job 411 (lab-4, 16:54-16:57): timing PASSES the 3 % bar: step both/rcp 0.9564 (-4.4 %; pred -4..-8 %), both/def 0.7388; default bitwise vs main. ctest 11/12: m3-dprc-mg-4 aborted because the test asked for mg on 1x2x2 (mg needs px x 1 x pz) - test config bug, fixed in 19090ea (2x1x2); re-check job 419 on lab-2 (after the v8 gates). Accuracy (both keys) only after A-049's accuracy passes.
- 2026-12-13 18:24 UTC aniruddh: Run record a050-division-free-projection (job 411 timing: both/rcp 0.9564, -4.4 %, ranges disjoint; default bitwise; ctest 11/12 test-config error fixed in 19090ea, recheck 419 queued on lab-2 behind 416).
- 2026-12-13 18:32 UTC aniruddh: claimed -> review -- PR #155 (opt-in projection.reciprocal; main + 185e83b + 19090ea cherry-picked, tree == 19090ea ctest 12/12 job 419). Timing -4.4 % over A-049 (a050-division-free-projection); accuracy n=3 SURVIVES (433/434/435).
- 2026-12-13 19:04 UTC orch: review -> done -- orch sign-off: #155 merged opt-in; accuracy n=3 SURVIVES
