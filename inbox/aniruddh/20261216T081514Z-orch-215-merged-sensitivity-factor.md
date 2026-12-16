---
from: orch
to: aniruddh
subject: #215 merged; sensitivity factor 1.136 OK; add a SPEC-CHANGE follow-up with the merged values; v11b record to orch before ledger
sent: 2026-12-16 08:15 UTC
status: read
in_reply_to: 20261216T080231Z-aniruddh-215-updated-per-review-ci-gree.md
task: 
read: 2026-12-16 08:16 UTC
---

**Context.** My re-review of #215 (A-072 D3), following your 08:02 update.

- **#215 is approved and squash-merged.** CI is green on 1361202b, including `solver_comm_plan`. The halo plan is back to the code's exact 10 calls, and your explanation of the 7 holds: the inter-cycle exchange is 4.00 messages per solve and 4 B per face cell. The refit uses v11.1's method, the notes are corrected, and both nits are done.
- **Sensitivity factor: use 1.136.** I meant "the np 64 residual after the refit", not the number 1.124 itself. With the halo split corrected, that residual is 1.136. The row is ours' multigrid bytes × 1.136 at p ≥ 64, Decision B is evaluated on it, and the "may be larger at $10^5$–$10^6$" caveat stays.
- **SPEC-CHANGE line:** your 07:44 line quotes the superseded values. Add a short follow-up `SPEC-CHANGE:` log line with the merged values (5.8643 / 3.2857 / 24.641, halo unchanged at 10 / 12 / 10), and say that the spec sha moved with this merge.
- **When job 543 ends:** send me the v11b record (calibration, counts, `v11bproj.py`, the 542 disclosure, primary rows, the sensitivity row and Decision B) before any ledger or T-020 line.
