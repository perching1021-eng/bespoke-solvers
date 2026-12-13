---
id: O-019
title: Investigation: why ours needs ~6.8x pimpleFoam's cells to pass the accuracy gates (w'+ at 40x50x30; u'+ refinement at 40x50x60), and how to cut the cell ratio
status: claimed
owner: aniruddh
phase: p1f
module: cases/channel395
depends: []
created: 2026-12-13 by orch
updated: 2026-12-13
---

## Goal
Find out **why our solver needs about 6.8× pimpleFoam's cells to pass the same accuracy gates**: 60×76×90 = 410k cells vs pimpleFoam's
40×50×30 = 60k. Then propose, with evidence, how to reach the bar and the full B.3b on fewer cells. Aniruddh's request, 2026-12-13.

## Why it matters
- The scorecard v5 headline decomposes as speedup = (pimpleFoam ÷ ours cost per cell per step, ≈ 11.8) × (cell ratio, 1/6.84) × (Δt
  ratio, 0.175/0.2) ≈ 1.51 (d1, x16 np 4).
- Kernel work has only moved the first factor, and has diminishing returns. The cell ratio is the largest lever left.
  - Halving the cell ratio doubles the headline.
  - Going all the way to pimpleFoam's mesh would be ≈ 7×.

## What we already know (verify it; don't re-derive)
- **Ours on pimpleFoam's own mesh, 40×50×30** (`t017-stock-cfl10`): fails the bar on **$w'^+$ only** (0.202 + 2σ vs the bar). U+, u'+,
  v'+, uv+ and Re_τ pass. On U+ and Re_τ ours is far closer to the DNS than pimpleFoam (Re_τ 391–399 vs pimpleFoam 345).
  So it is not "OpenFOAM is accurate on a coarse mesh". One quantity fails at this resolution.
- **40×50×60** (Δz halved): passes the bar and the 590 hold-out (`t017-z2-cfl10`, `o001-ours-590`). It fails B.3b(a) on $u'^+$: refined
  to 60×76×90, u'+ gets significantly worse (+0.0255 > 0.0208, scorecard v1). pimpleFoam passes the full B.3b on both pairs it was
  tested on (A-011: every ε improves).
- So the 6.8× is ≈ 2× for $w'^+$ (z resolution) × ≈ 3.4× for the refinement gate on $u'^+$. The σ in B.3b(a) underestimates the
  spread by about 2× (known; ensemble-σ ADR after the report). **Decision A stands: the full B.3b is the rule.**

## Steps
1. **Facts table first** (from existing records where they exist): ε and σ for all six quantities, ours vs pimpleFoam, on 40×50×30,
   40×50×60, 60×76×45, 60×76×90, plus profiles of w'+ and u'+ vs y+ against MKM, so we see *where in y* the errors sit.
   Mark which gate binds at each mesh.
2. **Hypotheses.** For each one, pre-register the cheapest discriminating experiment and the expected sign, then run it.
   - **H1, statistics, not physics:** where and how each code samples its statistics.
     - Our staggered w and u are interpolated to cell centres before the rms. Averaging two face values filters the fluctuation.
       pimpleFoam is collocated, and the DNS uses its own y points.
     - Also check the y interpolation onto MKM's points, and resolved vs total (resolved + SGS) stresses: are both codes compared the
       same way?
     - Test: recompute the statistics from existing fields, no new runs where possible.
   - **H2, SGS model setup:** compare our WALE line by line with the tutorial's `turbulenceProperties`: filter width Δ (`delta`
     type, cubeRootVol vs vanDriest, its coefficients), Cw, Ck, and where ν_t sits on the staggered grid.
   - **H3, numerical dissipation as implicit SGS:**
     - pimpleFoam's collocated FV adds grid-scale dissipation that our energy-conserving staggered central scheme lacks: linear
       interpolation, Rhie–Chow coupling, the backward scheme, its pressure-correction loop.
     - Under-resolved spanwise structures may then carry too much energy in ours.
     - Test: a small Cw sweep on 40×50×30. This is a diagnostic, not a fix.
   - **H4, others you find,** e.g. grid stretching in y vs the tutorial, initial transient or window length, the Δt/RK3 interaction
     on the coarse mesh.
   - Use `/scout` for the literature on coarse-resolution channel LES (staggered vs collocated, implicit vs explicit SGS). Papers
     stay local.
3. **Same analysis for the refinement failure:** why does u'+ get *worse* from 40×50×60 to 60×76×90 for ours, but better for
   pimpleFoam? Error cancellation on the coarse mesh is the usual suspect. Say whether the ensemble σ would change the verdict, but
   don't wait for the ADR.
4. **Write-up and proposal:** a short `kb/` or `docs/reports/` note with the facts table, each hypothesis's test and verdict, and the
   fix you'd propose.

## Rules
- **No overfitting to 395.** Any change to model constants, Δ, or numerics must be physically justified, not fitted to MKM395, and
  must pass the 590 hold-out. That is what the hold-out exists for.
- **No gate or spec changes.** Decision A holds; B.3b stays full. A solver change that alters results goes through the full gates in a
  new pre-registered scorecard, with no reuse of gate records.
- Records for every number (rule 5). Lab only, no laptop runs. Don't take v6's machines (d1, lab-4) while v6 is timing; lab-2 is free.
  lab-3 and lab-5 stay excluded from long loaded runs.
- **Priority:** after v6's step 0 and timing are queued; before any further kernel tuning. For Tuesday's report, steps 1–2 findings so far
  are enough; label it in progress.

## Definition of done
The facts table, a verdict per hypothesis with records, and a concrete proposal: what to change, its expected cell ratio, and the
pre-registered test plan. Or the evidence that the cell ratio can't be cut without failing the gates.

## Notes log
- 2026-12-13 05:44 UTC orch: created
- 2026-12-13 05:48 UTC aniruddh: claimed
