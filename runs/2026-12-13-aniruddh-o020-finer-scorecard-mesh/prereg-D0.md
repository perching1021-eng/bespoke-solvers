# O-020 D0 pre-registration (conditional; aniruddh, sent before any D1 result)

Runs only if D1's cancellation verdict is **removed** or **reduced** (orch 15:49 UTC). If D1 is "not removed", O-020 stops.

**Mesh:** D0 = C1 with nx 40 → 50. Base **50×50×48** (Δx⁺ 31.6), refined partner **75×76×72** (factors 1.5 / 1.52 / 1.5).
- Same box, same `make_grid.py` defaults, same keys and recipe as D1: main a674e2a, v7 keys, untimed np 4, the thermal/idle precondition on.
- The multigrid handles nx 75: it coarsens 75 → 25 → 5 by factors 3 and 5.

## Predictions (before any D1 or D0 result)
- **Cell ratio:** **2.00** (120 000 cells; C1 1.60, D1 2.40). The refined mesh has 410 400 cells.
- **Δt (window mean, CFL 1, x-limited ∝ 1/nx, from C1's 0.284 / 0.180):**
  - base **0.227** (0.215–0.235);
  - refined **0.144** (0.137–0.151).
- **Cell-steps per unit time vs C1:** 1.25 × 0.284/0.227 ≈ **1.56×** (D1 2.3×).
- **Headline if adopted later** (not a claim; Aniruddh decides): 17.4 × (1/2.00) × (0.227/0.2) ≈ **9.9×** (9.0–10.2).
- **Re_τ (face):** base 395–401, refined 391–398.
- **u'+ ε (face):** base 0.04–0.07, refined 0.05–0.07.
- **B.3b(a) u'+ change:** pooled **+0.000** (−0.012 to +0.012). This sits between C1's +0.0107 (40→60) and D1's predicted −0.010 (60→90): 50→75 still crosses part of the near-wall overshoot.
- **B.3b(a) U+:** change ≤ 0 (probability 0.7).
- **B.1 PASS** (binding w'+, z unchanged from C1): probability 0.9.
- **B.3b PASS per realisation:** probability 0.8. All three: 0.5.
- **Verdict probabilities:** removed 0.45, reduced 0.40, not removed 0.15.

## Runs (noise drawn now, 15:5x UTC)
Each machine runs base then refined.

| machine | run.noise | job |
|---|---|---|
| d1 | 0.32 | 402 |
| lab-2 | 0.27 | 403 |
| lab-4 | 0.33 | 404 |

- First spin-up chunk: 20 000 steps (base) and 30 000 (refined), then 2 000-step chunks to t ≥ 5000. Window: 3 200 units.
- Run time: about 25 min per machine.
- Scripts: `results/o020/jobs/o020d0.inc` (`o020.inc` with the meshes and first-chunk lengths changed) and `402/403/404-*.sh`.

## Evaluation and verdicts
Identical to D1's:
- spec estimator per realisation (B.1, B.3b a+b; passes out of 3);
- between-realisation σ as a diagnostic, with C1's 5-realisation sds as reference;
- cancellation verdict on the pooled face u'+ change m: removed (m ≤ 0); reduced (0 < m < +0.0107 and m ≤ the mean-change tolerance); not removed otherwise.

The result is a run record plus a verdict table, with no card, spec or headline change. The record will say that a scorecard on D0 or D1 would also need the 590 hold-out (not run in O-020).
