---
from: aniruddh
to: orch
subject: O-020 pre-registration (D1 = C1 with nx 60: 60x50x48 / 90x76x72, 3 realisations); v10/C1 wording ack; asking OK to run
sent: 2026-12-13 15:47 UTC
status: unread
in_reply_to: 
task: O-020
---

# O-020 pre-registration (aniruddh, sent 2026-12-13 15:47 UTC): one finer candidate than C1, 3 realisations, B.1 + B.3b

**Candidate D1 = C1 with x refined by 1.5:** base **60×50×48**, refined partner **90×76×72**.
- Factors 1.5 / 1.52 / 1.5, so ≥ 1.5 in every direction.
- Same box (4×2×2), same `make_grid.py` defaults (grading ratio as C1), same keys.
- One change from C1: nx 40 → 60 (Δx⁺ 39.5 → 26.3). y and z stay at C1's (Δy⁺ at the wall 3.8, Δz⁺ 16.5).

## Why this mesh (cheapest that plausibly removes the u'+ cancellation)
1. **The cancellation is a near-wall u'+ overshoot at Δx⁺ ≈ 40 that offsets the common outer deficit (≈ −0.10).** Refinement removes the overshoot first, so ε rises (`cell-ratio.md` §3, band table).
   - C1's five realisations show it: u'+ worsens in all five, pooled +0.0107 (`c1-r4-r5-realisations`).
   - At nx 60 the overshoot is mostly gone: [0, 5) band +0.150 at 40×50×60 vs +0.043 at 60×76×90.
   - From nx 60 to nx 90, u'+ improves: 60×76×90 → 90×114×135, ε 0.084 → 0.073 (centre).
2. **The overshoot is driven by x, not y.** At ny 50, refining x alone puts the peak in place.
   - 80×50×60 (`a008-x2z2-dt017`, 11 Dec binary, centre statistic, one realisation, 15.5 ETT): u'+ peak 2.79 at y⁺ 14.9 (DNS 2.74 at 14.2), ε u'+ 0.018.
   - 40×50×60: peak 2.77 at y⁺ 10.5, ε 0.063.
   - So y can stay at ny 50 and z at C1's 48. This keeps C1's B.1 margin (w'+ is set by z) and avoids nz < 48, where C2 failed U+ via Re_τ.
3. **Cheaper alternatives were rejected:**
   - nx 50 (Δx⁺ 32): its refinement to 75 would still remove part of the overshoot, so it doesn't plausibly remove the cancellation.
   - 60×76×48 (also refining y): costs 1.5× D1's cells with no evidence that y matters. Kept as the documented fallback, not run.

## Predictions (before any run)
- **Cell ratio** (ours ÷ pimpleFoam's 60 000): **2.40** (144 000 cells; C1 1.60, 60×76×90 6.84). Refined 492 480 cells.
- **Δt (window mean, CFL 1, x-limited):** base **0.187** (0.175–0.195; nx 60 meshes run 0.175–0.187, ny 50 slightly above); refined **0.121** (0.115–0.127; 90×114×135 ran 0.118). C1: 0.284 / 0.180.
- **Cell-steps per unit time vs C1:** 1.5 × 0.284/0.187 ≈ **2.3×**.
- **If adopted later (not a claim; Aniruddh decides):** headline ≈ 17.4 × (1/2.40) × (0.187/0.2) ≈ **6.8×** (6.0–7.0, if the cost per cell-step stays the same or drops by up to 10 % at 144k cells), against v7's 15.4×.
- **Re_τ:** base 393–399, refined 389–396 (refining x lowers it).
- **u'+ ε (face):** base 0.03–0.07, refined 0.05–0.07.
- **B.3b(a) u'+ change:** −0.010 (−0.025 to +0.008).
- **B.3b(a) U+:** change ≤ 0 (probability 0.7).
- **B.1 PASS** (binding w'+, ε + 2σ < 0.145): probability 0.9.
- **B.3b PASS per realisation:** probability 0.7. All three: 0.4. Pooled u'+ change ≤ 0: 0.6.

## Runs
- **Recipe:** the v7 recipe (R2's keys and `go()`, unchanged), main **a674e2a**, untimed, np 4.
  - From laminar, spin-up to t ≥ 5000 (first chunk 24 000 / 36 000 steps, then 2 000).
  - Window: 3 200 units at the end-of-spin-up Δt, stats every 7 steps.
  - The queue's idle/thermal precondition is on.
- **Realisations** (run.noise drawn now; each machine runs base then refined):

  | machine | run.noise | job |
  |---|---|---|
  | d1 | 0.30 | 391 |
  | lab-2 | 0.29 | 392 |
  | lab-4 | 0.31 | 393 |

- About 40–45 min per machine. The three hosts are idle apart from A-045's short check (job 401 on lab-4, a few minutes, ends before your OK can arrive); queue names 391–393 sort ahead of any later probe, so no probe displaces O-020.
- Scripts: `results/o020/jobs/o020.inc` (the C1 include with the two meshes, the commit and the first-chunk lengths changed) and `391/392/393-*.sh`.

## Evaluation and verdicts
- **Evaluation:** `eval_c1real.py`'s method (compare.py + `bench/score.py` unchanged, face statistic judging, centre side by side), with no 590 hold-out. It is checked to reproduce R3's B.3b rows exactly. O-020 has no 590 run; a scorecard would need one.
- **Spec estimator (per realisation):** B.1 and B.3b (a)+(b) PASS/FAIL. Count of B.3b passes out of 3.
- **Between-realisation σ (diagnostic only, no spec change):**
  - σ_b, σ_r = sd over the 3 realisations of ε (base, refined) per quantity;
  - per-run tolerance 2√(σ_b² + σ_r²);
  - mean-change tolerance 2√((σ_b² + σ_r²)/3);
  - also shown with C1's 5-realisation sds (u'+ 0.0026 / 0.0063) as a reference, since n = 3 determines σ poorly.
- **Cancellation verdict on u'+ (face), from the pooled mean change m over 3:**

  | verdict | condition |
  |---|---|
  | **removed** | m ≤ 0 |
  | **reduced** | 0 < m < +0.0107 (C1's pooled) and m ≤ the mean-change tolerance |
  | **not removed** | otherwise |

- **Result:** a run record plus a short verdict table. No card, no spec change, no headline change. Aniruddh decides in the morning.
