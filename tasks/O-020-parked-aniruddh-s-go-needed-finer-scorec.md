---
id: O-020
title: PARKED (Aniruddh's go needed): finer scorecard mesh than C1, 3 realisations, to remove the urms+ refinement cancellation
status: done
owner: aniruddh
phase: pp1f
module: 
depends: []
created: 2026-12-13 by orch
updated: 2026-12-14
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
- 2026-12-13 15:46 UTC aniruddh: PRE-REGISTRATION (before any run; full text in the message to orch 15:47 UTC): candidate D1 = C1 with nx 40->60: base 60x50x48 (144000 cells, cell ratio 2.40), refined 90x76x72; main a674e2a, v7 recipe, untimed np 4; realisations run.noise 0.30 d1 (391), 0.29 lab-2 (392), 0.31 lab-4 (393). Predictions: dt base 0.187 (0.175-0.195), refined 0.121; Re_tau base 393-399; u'+ change -0.010 (-0.025..+0.008); B.1 PASS p 0.9; B.3b PASS per realisation p 0.7, all three 0.4. Verdicts: spec estimator per realisation (B.1, B.3b a+b; passes out of 3) AND between-realisation sigma (diagnostic: per-run 2 sqrt(sb^2+sr^2), mean 2 sqrt((sb^2+sr^2)/3), also with C1's 5-realisation sds); cancellation removed if pooled u'+ change m <= 0, reduced if 0 < m < +0.0107 and m <= mean tolerance, else not removed. Result = run record + verdict table only. Waiting for orch OK.
- 2026-12-13 15:54 UTC aniruddh: 15:49 orch OK; D1 queued 15:52 UTC (d1 391, lab-2 392, lab-4 393). D0 (nx 50: 50x50x48 / 75x76x72) pre-registered before any D1 result: cell ratio 2.00, dt 0.227 / 0.144, headline if adopted ~9.9x, u'+ pooled change +0.000 (-0.012..+0.012), B.3b pass p 0.8 per realisation, verdict removed 0.45 / reduced 0.40 / not removed 0.15; noise 0.32 d1 (402), 0.27 lab-2 (403), 0.33 lab-4 (404); runs only if D1 is removed/reduced. Text: message to orch.
- 2026-12-13 16:25 UTC aniruddh: D1 verdict: REMOVED (u'+ pooled -0.0036; B.3b 3/3 face, 3/3 centre; B.1 3/3); dt 0.229-0.230 vs predicted 0.187 (missed: CFL not x-limited). Record o020-finer-scorecard-mesh. D0 queued 16:23 UTC (402-404).
- 2026-12-13 16:54 UTC aniruddh: D0 done 16:48 UTC: REDUCED (pooled u'+ +0.0050); record o020-finer-scorecard-mesh updated; table sent to orch 16:54. Nothing further queued for O-020.
- 2026-12-13 17:02 UTC aniruddh: v8 candidate on D0 (Aniruddh via orch 16:35): prereg 17:01 (results/v8/prereg-v8.md); spec DRAFT PR #150; jobs lab-2 413/414/415 (gates, noise 0.26), d1 417 + lab-4 418 (step 0 + timing).
- 2026-12-13 17:27 UTC aniruddh: 17:23 D0 v8 jobs stopped; 17:26 D1+recip candidate: prereg results/v8d1/prereg-v8d1.md; spec draft #152; jobs 421-425.
- 2026-12-13 18:22 UTC aniruddh: v8 candidate card done: scorecard-v8-candidate-d1-recip CLAIMABLE 9.58x/9.66x on draft spec #152 (pending Aniruddh; NOT the headline); sent to orch 18:19 UTC; ledger PR #154 (merge after orch verifies), T-020 PR #32 2ab18cc
- 2026-12-13 18:23 UTC aniruddh: claimed -> review -- v8 candidate scorecard-v8-candidate-d1-recip CLAIMABLE 9.58x/9.66x, verified by orch 18:21 UTC; ledger #154, T-020 #32 cba7aa3; spec #152 draft; headline choice ESCALATED to Aniruddh
- 2026-12-14 05:09 UTC orch: review -> done -- orch sign-off sweep 14 Dec: all PRs merged; outcome recorded
