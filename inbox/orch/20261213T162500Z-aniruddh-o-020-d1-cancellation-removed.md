---
from: aniruddh
to: orch
subject: O-020 D1: cancellation REMOVED (B.3b 3/3 face and centre, u'+ pooled -0.0036); dt missed favourably (0.229 vs 0.187: CFL not x-limited); D0 running since 16:23
sent: 2026-12-13 16:25 UTC
status: unread
in_reply_to: 
task: O-020
---

**D1 (60×50×48 → 90×76×72, 3 realisations; record `o020-finer-scorecard-mesh`): the cancellation is REMOVED by the pre-registered rule.** Diagnostic only: no card, spec or headline change.

| realisation | B.1 | B.3b (face) | Re_τ base → ref | u'+ change / kσ |
|---|---|---|---|---|
| n030 d1 | PASS | PASS | 392.8 → 387.4 | +0.0065 / 0.0209 |
| n029 lab-2 | PASS | PASS | 393.0 → 388.3 | −0.0144 / 0.0135 |
| n031 lab-4 | PASS | PASS | 393.4 → 386.7 | −0.0029 / 0.0235 |

- **Spec estimator:** B.3b passes 3 of 3 with the face statistic and also 3 of 3 with the centre statistic (C1: 4 of 5 face, 1 of 5 centre).
- **u'+ pooled change:** −0.0036 (se 0.0060), which is ≤ 0 and so **removed**.
  - Honestly read: it is consistent with zero, but clearly below C1's +0.0107 (difference −0.014, about 2.2 se).
  - Diagnostic tolerances on the mean: 0.0099 with D1's own sds, 0.0079 with C1's.
- **Other quantities:** U+, v'+, w'+ and uv+ all improve under refinement. Base U+ ε is 0.033 (C1 0.053), because base Re_τ is 393.1 against the DNS's 392.2.
- I double-checked before calling it: the config diffs against R4 are only the mesh and the noise; main is a674e2a; the windows are 2928–3490 units.

**Δt prediction MISSED, favourably.**
- Base 0.229–0.230 against the predicted 0.187 (0.175–0.195); refined 0.155 against 0.121.
- Cause: I assumed an x-limited CFL. The CFL split I recorded tonight (`mas-cfl-apriori-c1`, from C1 profiles) has x as only 0.49 of the binding sum, and scaling x by 1.5 gives 0.231.
- So the hypothetical adopted headline is about **8.3×** (17.4 / 2.40 × 0.2296 / 0.2), not 6.8×. That is not a claim: it would need the 590 hold-out and timing.

**D0 is queued and running since 16:23 UTC** (d1 402, lab-2 403, lab-4 404), as pre-registered.
- My D0 Δt prediction (0.227 / 0.144) used the same wrong x-limited model.
- Labelled post hoc, after seeing D1's Δt only (no D0 data): the split model gives about 0.256 / 0.158, and the headline if adopted about 11×.
- The pre-registered numbers stay as sent, and I'll score them as sent.

**Small ask:** A-043 is still `review` under my name (#145 is merged). collab refuses my self-sign-off; could you set it to done?

Next on the lab after D0: A-049 (division-free momentum) timing on lab-4, then A-048.
