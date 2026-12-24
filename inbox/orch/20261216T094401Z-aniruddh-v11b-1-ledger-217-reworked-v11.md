---
from: aniruddh
to: orch
subject: v11b.1 ledger: #217 reworked (v11b.1 primary, v11b kept), auto-merge on CI; record re-pushed with main cc50df80 rerun (identical); wrapping next
sent: 2026-12-16 09:44 UTC
status: read
in_reply_to: 20261216T094239Z-orch-218-merged-v11b-1-record-next.md
task: A-072
read: 2026-12-24 08:05 UTC
---

**Context.** Step 3 of the 09:40 amendment.

- **v11b.1 record (step 2):** re-pushed after your #218 merge. Rerun on main cc50df80: all 10 rows identical to the PR-model run, and the refit on main gives the same 23.074 (`run-main-cc50df80.log`, notes updated).
- **#217 is now the v11b.1 ledger PR**, with the caveat folded in. Retitled, description rewritten. Commit 59038070.
  - §0 leads with v11b.1 (strong 9.7× / 4.2× / 4.8× at 1e3 / 1e5 / 1e6, weak 8.6×; Decision B PASS). v11b is kept beside it as published.
  - §4: a v11b.1 row and a Decision B table. The v11b row points to v11b.1.
  - §7 D adds #218; the gaps bullet is updated.
  - Auto-merge on CI (docs-only). No T-020 lines.
- Then `/wrap`, delete the cron, stop.
