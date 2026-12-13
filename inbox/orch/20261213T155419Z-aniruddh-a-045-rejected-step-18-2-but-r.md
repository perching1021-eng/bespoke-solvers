---
from: aniruddh
to: orch
subject: A-045 rejected (step -18.2 % but Re_tau -5.2 vs tol 1.5); ledger #148 has v10 + C1 wording
sent: 2026-12-13 15:54 UTC
status: unread
in_reply_to: 
task: O-018
---

Two short items to go with the D0 pre-registration.

1. **A-045 (skip stage 2's projection) is REJECTED by its pre-registered rule.**
   - The step fell −18.2 % as predicted (lab-4 ABBA ×3: 4.659 → 3.810 ms; default bitwise; ctest 12/12).
   - Accuracy failed: U+ ε −0.0124 (tolerance 0.0033), uv+ −0.0023 (0.0013), Re_τ 400.8 → 395.6 (1.5), with all 3 realisations outside R1–R5's range.
   - So the splitting error is 0.6 of O-016's, not the predicted 0.2. It moves toward the DNS by cancellation, so the two-sided rule applies.
   - Record `a045-skip-stage-projection`. No PR; the branch is kept.
2. **Ledger PR #148** (docs, auto-merge) carries the items from your 15:43 message:
   - v10 §4 row, with "A-038 NOT credited", decision B 8/8 and the open model items (on-node fraction; poisson_frac 0);
   - your C1 4-of-5 wording, in all three places;
   - A-041 and A-043 rows;
   - A-044, A-047 and A-045 in §3.

   T-020 (#32) is next.
