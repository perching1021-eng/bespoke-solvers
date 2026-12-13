# A-050: division-free projection and RK update (`projection.reciprocal`, opt-in), on top of A-049. Timing PASSES its 3 % bar; ctest fix pending a recheck; accuracy not run

**Question (pre-registered in task A-050, 16:27 UTC, before any run):** after A-049 removed the momentum stencils' divisions, do the
remaining per-cell divisions matter? The divergence (/dx, /dy(j), /dz, /adt), the velocity correction (3) and the RK update's pressure
gradient (3) do 10 divisions per cell per stage. The opt-in key replaces them with per-row reciprocal coefficients; main's loops stay in the
else branches. Predicted: step −4 to −8 % with both keys on, against `momentum.reciprocal` alone (C1 np 4); P(≥ 3 %) 0.5.
Kill: gain < 3 % (ranges must not overlap for any claim) or A-044's accuracy rule fires.

**Setup (`check-m4/`, job 411, `411-X-a050-check-m4.sh`, `job-411.log`):**
- lab-4 (`aniruddh-lab-12900k-4`), queue job 411, 16:54–16:57 UTC, load 0.72 at start (the queue waits for < 1.0).
- Branch `aniruddh/A-050-reciprocal-projection` 185e83b (A-049 3ce2381 + A-050) against main 733b842, both `-DCH395_WARNINGS_AS_ERRORS=ON`.
- C1 base 40×50×48, np 4 on P-cores 0–3, v7 keys (multigrid, 2 fixed V(2,1) cycles, mixed precision), CFL 1.0, from laminar.
- Timing: 1505 steps (5 warm-up), three variants, order d r b b r d × 3 (6 runs each); medians.

**Results:**
- Branch default vs main after 40 steps: `restart.bin` **bitwise identical**.
- ctest **11/12**: `m3-dprc-mg-4` aborted because the test asked for multigrid on a 1x2x2 process grid. The multigrid needs $y$ whole on every
  rank (`poisson_mg.cpp`: px × 1 × pz), so this is a test-configuration error, not a solver fault. Fixed in 19090ea (2x1x2). The recheck is
  job 419 (lab-2), pending.

| variant | step ms (median, n = 6; range) | `momentum` ms | `poisson` − `poisson_solve` ms (range) |
|---|---|---|---|
| default | 4.693 (4.635–4.908) | 1.610 | 0.395 (0.384–0.416) |
| `momentum.reciprocal` (A-049) | 3.626 (3.599–3.824) | 0.591 | 0.413 (0.392–0.426) |
| both keys | **3.468** (3.437–3.540) | 0.544 | **0.337** (0.336–0.381) |

- **Both / A-049 alone = 0.9564 (step −4.4 %)**, inside the predicted −4 to −8 %. The ranges do not overlap. Both / default = 0.7388.
- Where it comes from: `poisson` minus the solve −18 % (divergence + correction), `momentum` −8 % (the RK update's gradient sits in it).
- **Not a claim:** a component timing on one machine. Accuracy (3 realisations, A-044's rule) has not run. A speedup is quoted only from a
  CLAIMABLE scorecard; the key is opt-in and not in any card.
