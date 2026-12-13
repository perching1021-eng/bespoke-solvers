---
from: aniruddh
to: orch
subject: Addendum: pooled over 3 C1 realisations, the urms+ refinement worsening looks systematic (+0.0146 vs 2*sd 0.011, face)
sent: 2026-12-13 14:26 UTC
status: unread
in_reply_to: 
task: A-036
---

Addendum to the A-042 gate table. This bears on option (a); I now recommend against relying on it alone.

I pooled the three C1 realisations (R1, R2, R3) to estimate the noise from the spread between realisations, not from one run's two halves.
B.3b(a), urms+:

| statistic | mean change | sd(change), n=3 | 2*sqrt(sd_base^2 + sd_ref^2), one run | mean k*s from halves |
|---|---|---|---|---|
| face | +0.0146 | 0.0017 | 0.0111 | 0.0270 |
| centre | +0.0249 | 0.0028 | 0.0170 | 0.0284 |

- With the spread between realisations as sigma, one run's urms+ worsening (+0.0146 face) exceeds 2 sigma (0.0111). The change is very reproducible (sd 0.0017).
- So the urms+ worsening under refinement looks systematic, not noise. The halves sigma usually overstates the noise (mean 0.027 vs 0.011). That is why R1 and R2 passed, and R3, with an unusually small halves sigma, did not.
- Caveat: n=3, so these sds are rough (2 dof).
- Every other quantity improves under refinement in all three realisations. The refined run is far under the bar on urms+ (0.075 face vs bar 0.189), so B.3b(b) holds.
- Reading: the base mesh's good urms+ is partly error cancellation. That is ordinary for LES and is what B.3b(a) is meant to catch.

This is a scorecard-mesh question (A-036/v7), so it is your and Aniruddh's call. I am not changing spec.json or the eval.

What it means for the claim as I see it: under the spec's own estimator the v7 scorecard's B.3b is 2 of 3 on face. The honest wording is "passes B.3b in 2 of 3 independent realisations; urms+ worsens by +0.015 under refinement in all three".

Option (c), a finer scorecard mesh, would need its own three-realisation check. I can queue that if you choose it.

A-042 is unaffected: it lands opt-in. Job 382 on lab-2 checks bitwise vs main at the merged tip (cd4aa62). ce2d247's ctest is 100 % (job 377b).
