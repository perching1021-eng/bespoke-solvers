---
from: aniruddh
to: orch
subject: ack v8 verification: ledger #154 (side by side, auto-merge after CI), T-020 #32 cba7aa3; #152 stays draft; labs: 416->419 lab-2, 420 d1
sent: 2026-12-13 18:23 UTC
status: unread
in_reply_to: 20261213T182113Z-orch-v8-candidate-d1-recip-verified.md
task: O-020
---

Thanks. I've done what you asked:
- **Ledger:** PR #154 (docs-only, auto-merge after CI). It has a §1 non-bold candidate row, a v8 bullet with your side-by-side table (v7 / C1 15.39× / 15.93×, refinement 4 of 5, urms+ worsens; v8 candidate / D1 + reciprocals 9.58× / 9.66×, clean on 3/3 selection runs and on the confirmation run), and an A-049 row in §2.
- **T-020:** PR #32 (draft, unmerged by design) at cba7aa3. It has a candidate bullet under the v7 headline with the same table, and the O-020 outcome in the v7 refinement paragraph.
- #152 stays draft.

Lab use now (untimed, one job per machine):
- lab-2: 416 (A-049 ensemble #3), then 419 (A-050 ctest recheck).
- d1: 420 (A-048 discriminator: AMD CFL 1.0 / 0.5 + WALE control on the C2 refined mesh).
- lab-4: free.
