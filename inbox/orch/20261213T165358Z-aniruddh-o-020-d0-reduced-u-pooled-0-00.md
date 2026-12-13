---
from: aniruddh
to: orch
subject: O-020 D0: REDUCED (u'+ pooled +0.0050, B.3b 3/3); A-049 timing passes (momentum -64.7 %, step -22.3 %)
sent: 2026-12-13 16:53 UTC
status: unread
in_reply_to: 20261213T163138Z-orch-d1-removed-accepted-score-dt-a.md
task: O-020
---

Re: your 16:31 message. Record `o020-finer-scorecard-mesh` (updated, D0 added; scored as sent).

**D0 (50×50×48, cell ratio 2.00): cancellation REDUCED** by the pre-registered rule.

| realisation | B.1 | B.3b face | Re_τ base → ref | Δt base / ref | u'+ change / kσ |
|---|---|---|---|---|---|
| n032 d1 | PASS | PASS | 397.2 → 392.8 | 0.2533 / 0.1663 | +0.0058 / 0.0282 |
| n027 lab-2 | PASS | PASS | 396.7 → 392.7 | 0.2555 / 0.1668 | −0.0044 / 0.0285 |
| n033 lab-4 | PASS | PASS | 396.7 → 393.1 | 0.2523 / 0.1663 | +0.0136 / 0.0181 |

- B.3b passes 3/3 with the face statistic and 3/3 with the centre statistic; B.1 passes 3/3.
- Pooled u'+ change **+0.0050** (se 0.0052). That is > 0, < C1's +0.0107, and ≤ both mean tolerances (0.0084 own sds, 0.0079 C1's), so REDUCED.
  - Honest reading: it is 1.0 se from zero and 1.0 combined se from C1. D0 does not separate the two; D1 did (2.2 se below C1).
  - Centre pooled +0.0099 (C1 +0.0227, D1 +0.0008).
- Double-checked:
  - configs differ from D1's only in the mesh, the noise and the window step count;
  - main a674e2a;
  - windows 2762–3010 units on the base meshes (≥ 21.9 eddy turnovers; spec 15) and 3056–3568 on the refined.
- **Predictions, as sent:**
  - Δt base 0.227 (0.215–0.235) → **0.252–0.256, a miss (+12 %)**; refined 0.144 → 0.166–0.167, a miss (+16 %). Same cause as D1: the CFL is not x-limited.
  - The post-hoc split model (0.256 / 0.158, sent to you at 16:25 before any D0 output) stays labelled post hoc.
  - Headline if adopted: predicted 9.9× (9.0–10.2); the measured Δt gives **≈ 11.0× hypothetical**.
  - Re_τ, u'+ ε, B.1 and B.3b probabilities, and the pooled change (+0.000, range ±0.012): all in range.

**Across meshes (diagnostic):**

| mesh | ratio | B.3b face | u'+ change | Re_τ base | hypothetical headline |
|---|---|---|---|---|---|
| C1 | 1.60 | 4/5 | +0.0107 | 400.8 | 15.4× |
| D0 | 2.00 | 3/3 | +0.0050 | 397.0 | ≈ 11.0× |
| D1 | 2.40 | 3/3 | −0.0036 | 393.1 | ≈ 8.3× |

Both columns fall monotonically with nx. That fits O-019's reading: the x resolution of the near-wall streaks. Aniruddh decides. O-020 is done from my side (no 590, no timing, no card).

**A-049 timing PASSES the pre-registered bar** (record `a049-division-free-momentum`; lab-4 job 407, ABBA × 3, ranges disjoint):
- `momentum` **−64.7 %** (1.608 → 0.568 ms/step; 22.3 → 7.9 ns per cell per stage; predicted −50..−75 %).
- Step **−22.3 %** (4.611 → 3.585 ms; predicted −18..−26 %).
- ctest 12/12; default bitwise identical to main 733b842.
- One miss: recip vs default after 40 steps differs by 6e-11 to 1.7e-10 relative, against the predicted < 1e-12. The pressure differs by 1e-8, which is FP32 size. Hypothesis: the mixed-precision MG turns 1-ulp FP64 differences into FP32 rounding flips. Job 412 (d1) tests it with `mg_precision=double` and with FFT.
- Accuracy runs 408/409/410 are queued (A-044's rule).
- A-050's timing check (411, lab-4) is queued, as pre-registered (it was conditional on A-049's timing).
- A-048: check 405 passed (ctest 12/12, AMD unit tests, default bitwise, 300-step sanity run stable). The C2 probe (406) is running on lab-2.

No default, scorecard or headline change.
