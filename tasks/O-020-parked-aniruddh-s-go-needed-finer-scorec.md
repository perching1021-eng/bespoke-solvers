---
id: O-020
title: PARKED (Aniruddh's go needed): finer scorecard mesh than C1, 3 realisations, to remove the urms+ refinement cancellation
status: claimed
owner: aniruddh
phase: pp1f
module: 
depends: []
created: 2026-12-13 by orch
updated: 2026-12-13
---

**OPEN ITEM, parked until Aniruddh says go** (his words, 13 Dec ~14:55 UTC: "do 2 later, treat it as an open item, I'll tell you when to do it, first complete v10").

**What:** a slightly finer scorecard mesh than C1 (40×50×48), to remove C1's urms+ error cancellation.

**Why:** C1's B.3b(a) urms+ passes in 2 of 3 realisations, and pooled over R1–R3 it worsens by +0.0146 under refinement (sd 0.0017, against 2σ between realisations of 0.011). Records: `a042-fused-reductions-gates`, `a036-c1-confirmation-noise029`, `a036-cell-ratio-candidates-lab-12900k-2`.

**When started (not before):**
- Pick the cheapest candidate that plausibly removes the cancellation, with the reasoning written down.
- **Pre-register before any result:**
  - the mesh;
  - 3 realisations, each base + refined;
  - verdicts under the spec's estimator AND under the between-realisation σ (diagnostic only, no spec change);
  - the predicted cell ratio and Δt.
- The result is a run record only: no card and no spec change until Aniruddh decides.

**Meanwhile:** v7/C1 stays the headline (15.4×) with the 2-of-3 disclosure, per his option 1.

## Notes log
- 2026-12-13 14:49 UTC orch: created
- 2026-12-13 14:49 UTC orch: open -> blocked -- parked: waits for Aniruddh's go (13 Dec ~14:55 UTC). Do not start.
- 2026-12-13 14:52 UTC orch: Aniruddh 13 Dec ~15:00 UTC: run overnight AFTER v10 is accepted; orch opens it then; pre-registration needs orch OK before any run.
- 2026-12-13 15:43 UTC orch: blocked -> open -- orch 15:45 UTC: v10 accepted -> O-020 opened per Aniruddh's plan; send the pre-registration and wait for orch OK before any run
- 2026-12-13 15:46 UTC aniruddh: claimed
