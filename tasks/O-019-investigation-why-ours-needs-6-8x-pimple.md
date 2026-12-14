---
id: O-019
title: Investigation: why ours needs ~6.8x pimpleFoam's cells to pass the accuracy gates (w'+ at 40x50x30; u'+ refinement at 40x50x60), and how to cut the cell ratio
status: done
owner: aniruddh
phase: p1f
module: cases/channel395
depends: []
created: 2026-12-13 by orch
updated: 2026-12-14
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
- 2026-12-13 06:06 UTC aniruddh: PRE-REGISTRATION (06:2x UTC, before lab-2 job 348 is queued). Build: branch aniruddh/O-019-face-variance 03e8e12 = main 4ce3d82 + Stats face
accumulators (profile.csv unchanged; profile_face*.csv adds uu, ww from u, w at their own faces). Untimed, lab-2, two lanes of 3 P-cores.
E1 (H1, statistic): R1 = v4 acc recipe exactly (60x76x90 np3 1x1x3, o016 restart, 18923 steps, stats 1183/12, mg keys). Expect profile.csv
BYTE-IDENTICAL to a025-v4-acc-60x76x90-lab-12900k-2 (step 0 showed v6 == v4 on this config); then profile_face.csv is the face statistic of
the gate run itself. R2 = 40x50x60 from t017 z2-s1, 11030 steps every 7, cfl 1, defaults (fresh sample of t017-z2-w24). R3 = 40x50x30 from
t017 stock-s1, 13540 steps, stats from 3390 (1000-unit discard) every 7. Prediction from snapshots: face ww lowers eps_w'+ (R3 ~0.20 -> ~0.14,
R2 ~0.07 -> ~0.058, R1 0.059 -> ~0.052); face uu lowers eps_u'+ by ~0.015-0.02. Verdict: H1 is MATERIAL if R3's face eps_w'+ is lower by
>= 0.04; it EXPLAINS the 40x50x30 w'+ failure only if face eps+2sigma <= 0.1447 (snapshots predict ~0.157: not fully).
E2 (H4, box size; why u'+ gets worse with refinement): R4 = 40x50x60 in 4x2x2, R5 = 64x50x96 in 6.4x2x3.2 (same dx, dz, y grid; ~MKM's
2pi x pi box). Both from laminar (deterministic noise 0.3), 29600 steps, stats from 18500 every 7 (>= 5000 units discard, ~3000-unit window),
cfl 1, defaults. Prediction if the box truncates the outer large scales: mean signed u'+ error over y+ >= 100 rises by >= 0.05 in R5 vs R4
(R4 ~ -0.10). |change| < 0.03: box size rejected as the cause.
E3 (H3, Cw diagnostic, not a fix): R6, R7 = R3 with sgs.cw 0.5 and 0.2. H3 (extra dissipation helps w'+) predicts eps_w'+ better at
Cw 0.5. Existing Cw=0 (o007-ours-nosgs 0.191 vs 0.202) suggests the opposite; my prediction: Cw 0.5 is worse or equal on w'+. H3 is
supported only if Cw 0.5 improves eps_w'+ by > 2 sigma_comb vs R3.
No gate or spec use of any of this; a result-changing proposal comes later as its own pre-registered card.
- 2026-12-13 06:10 UTC aniruddh: Literature prior for H4-box, written BEFORE job 348's result: Lozano-Duran & Jimenez 2014 (Phys. Fluids 26, 011702; DNS Re_tau 550-4200, Table I): 2pi h x pi h reproduces the one-point statistics of 8pi x 3pi and 60pi x 6pi boxes; S950 (pi h x pi/2 h) has 'only minor differences in the mean-squared fluctuations'; only VS950 (pi/2 x pi/4) deviates strongly above y/h ~ 0.25; boxes with Lz <= pi/2 differ most in the MEAN profile. Our tutorial box 4h x 2h (1.27pi x 0.64pi) lies between S and M, so the literature predicts a SMALL box effect on u'+: my prior for H4-box explaining a ~0.1 (7 %) outer u'+ deficit is weak. Caveat: Re_tau 950 vs 395 (the box in outer units is what matters). Paper local only (papers stay local).
- 2026-12-13 06:36 UTC aniruddh: PRE-REGISTRATION (exploratory, per Aniruddh's middle-path decision; before lab-2 job 349 is queued): ours on 60x76x45 (pimpleFoam's A-011 refined mesh), build-o019 (main 4ce3d82 + face stats; both statistics written), from laminar, 43000 steps, stats from 27000 every 7 (>= ~5000 units discard, ~3000-unit window), cfl 1, defaults, np 3. Report B.1 for 60x76x45 and B.3b(a) for 40x50x30 -> 60x76x45 (base: R3-stock of o019-h1-h3-h4, same build; also t017-stock-cfl10) in both normalisations and both statistics; every combination reported, none used for a gate. My expectation: w'+ improves strongly (dz+ 17.5); u'+ near-wall peak moves out so u'+ eps may rise; B.3b(a) u'+ own-u_tau: pass is slightly more likely than fail (base 0.072 is high), not a confident call.
- 2026-12-13 07:05 UTC aniruddh: #111 merged (8a5bd56) after identity jobs 350/351 (o019-vvf-identity-lab-12900k-2). H1 restated with VVF in that record. A-036 now waits only for Aniruddh's statistic decision.
- 2026-12-14 00:21 UTC aniruddh: claimed -> review -- Housekeeping 2026-12-14: the investigation is answered. The ~6.8x cell ratio came from w'+ at 40x50x30 and u'+ refinement at 40x50x60; the face statistic (orch/Aniruddh's choice) and the C1 mesh cut it to 1.60 (A-036 -> v7). The residual u'+ refinement worsening went to O-020 (parked, Aniruddh's go) and the D1 v8 candidate (#152 draft). orch: please close or redirect.
- 2026-12-14 05:09 UTC orch: review -> done -- orch sign-off sweep 14 Dec: all PRs merged; outcome recorded
