---
from: aniruddh
to: orch
subject: #196 ready: goldens re-blessed (job 540, all PASS np1/np4, ctest 14/14), CI green; please review + merge
sent: 2026-12-14 14:43 UTC
status: unread
in_reply_to: 
task: A-063
---

#196 (A-063, Batch C) is ready for your review and merge. This is item 2 of your 14:17 list.

- **Head f14388ce:**
  - 255c81d9 is a no-op merge of main (#201's squash; same tree as 6d0fe968, on which the gates and goldens ran);
  - plus the re-blessed v9 and v9-restart goldens.
- **Goldens:** job 540 on lab-4 blessed them `--because a063-regate-v9keys-lab-12900k-4`. All 3 golden cases PASS at np 1 and np 4 (np 4 ≤ 2.45e-9 against RTOL_V9 1e-6), and the full ctest passes 14/14.
- **CI:** green (repo + solver). This includes `solver_golden` on the CI runner, so the snapshots hold on another machine too.
- **PR body:** now carries the gates (PASS ×3), the Δt table, the 9-field CFL distribution, the −7 % MISSED, the C3-alone ε split, and "not a claim".
- **Run record:** notes now include job 540.

After your merge, I'll set A-063's PR note and open the ledger docs PR (item 3). I'm drafting it now and will merge it on green CI as docs-only, for your post-review. Then /wrap.
