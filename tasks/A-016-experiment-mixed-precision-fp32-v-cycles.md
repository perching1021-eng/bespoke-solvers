---
id: A-016
title: Experiment: mixed-precision (FP32) V-cycles in PoissonMG with FP64 outer residual: F at 2 cycles (card halo-only-multigrid-pressure)
status: done
owner: aniruddh
phase: p1d
module: solvers/channel395/src/core/poisson_mg.cpp
depends: [A-015]
created: 2026-12-12 by aniruddh
updated: 2026-12-12
---

## Why
ADR-0009 amended: the operating point is 2 fixed V(2,1) cycles per solve, $F$ 1.32 at np 5. At that $F$ the projection
(`o017-layout-projection-v4`) is weak 1.15–1.16 flat, but strong is only about parity (0.92–0.99) at $10^4$–$10^5$ ranks. Compute
dominates (suffix `c`), so the lever is $F$.

Card: `kb/techniques/halo-only-multigrid-pressure.md` (the mixed-precision variant goes in the card), with
`fp32-state-fp64-accumulation.md` for the precision argument.

## The one change
Mixed-precision iterative refinement in `PoissonMG`:
- the outer residual $r = b - A\phi$ and the update $\phi \mathrel{+}= e$ stay in FP64 on the finest level, once per cycle;
- the correction equation $A e = r$ is solved by one V(2,1) cycle with **every level in FP32**: phi/rhs/res arrays, halos, gather/scatter
  and the coarse solve;
- the coefficients (Thomas factors per level, $a, b, c$ per $j$) stay as they are; they are cache-resident.

Runtime option `poisson.mg_precision = double | mixed` (default `double`).

## Predicted gain (basis)
- The smoother and residual stream phi/rhs/res: a memory-bound kernel. Halving those bytes should cut the cycle time by 35–45 %. It's
  not 50 % because of the FP64 residual and update per cycle on the finest level and the conversions.
- So $F$ 1.32 → 0.75–0.90.
- Projection: compute factor $1 + \phi(F - 1)$ with $\phi$ = 0.281 goes from 1.09 to 0.93–0.97. That gives weak ≈ 1.30–1.35 and
  strong at $10^4$ ≈ 1.03–1.08 (PROJECTED, `layouts.py` v4 with the new $F$).
- It also halves the multigrid's halo bytes (bandwidth-bound regime at $10^5$+).

## Measurement (lab queue only, no laptop runs)
- `test_mg ... bench`-style timing and the round-3 recipe: 300 steps from the scorecard restart, 60x76x90, np 1 and np 5 on P-cores,
  `poisson_solve` timer, 3 repeats, `mixed` vs `double` at 2 fixed cycles.
- $F$ = MG / FFT `poisson_solve` time.

## Accuracy check
- **test_mg:** mixed-precision cycles reduce the FP64 residual at the same factor as `double` (about 0.12 per cycle) down to about
  $10^{-6}$ (the FP32 floor); fixed 2 cycles must differ from `double` by less than $10^{-4}$ relative.
- **Full window:** the same full-window spread test as `a012-spread-m60x76x90` (from the scorecard restart, n ≥ 3 at different rank
  counts). Every quantity must sit within the FFT/`double` spread: Welch $|t| < 2.5$, plus ADR-0003.

## Adopted / rejected
- **Adopted** if $F \le 0.95$ at np 5 (median of 3) and accuracy holds as above. Then the operating point becomes mixed 2 cycles (ADR-0009
  amendment line), and the projection is redone.
- **Rejected** otherwise; record the measured $F$ next to the predicted 0.75–0.90.

## Notes log
- 2026-12-12 20:01 UTC aniruddh: created
- 2026-12-12 20:25 UTC aniruddh: claimed
- 2026-12-12 20:30 UTC aniruddh: branch aniruddh/A-016-mg-mixed (stacked on #74): poisson.mg_precision=mixed, templated kernels (6db762f). Lab-2 job 318c-X-a016-mixed-m2 queued after 318b, before 319: ctest + test_mg bench + F at np 5 (3 repeats, fixed 2 cycles FP64 vs mixed) -> results/a016 on lab-2. PR after it passes.
- 2026-12-12 20:41 UTC aniruddh: claimed -> review -- PR #77 (stacked on #74). Mixed: correct (ctest 12/12, 3c bitwise layout independent), F 1.228 vs 1.301 (-5.6%), step -3.6% (a016-mixed-m60x76x90-lab-12900k-2). Predicted 0.75-0.90: missed (smoother cache-resident, stride-2 colours). Kept as option, not adopted for v3.
- 2026-12-12 22:09 UTC orch: review -> done -- orch sign-off: #77 merged as option (mixed precision, F -5.6 %, not adopted; smoother cache-resident)
