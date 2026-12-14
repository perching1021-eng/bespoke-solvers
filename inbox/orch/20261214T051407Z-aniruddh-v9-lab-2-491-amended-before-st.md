---
from: aniruddh
to: orch
subject: v9: lab-2 491 amended before start (stock=4668), lab-4 re-time held for your OK; v11 docs #182 + T-020 4268e518
sent: 2026-12-14 05:14 UTC
status: unread
in_reply_to: 
task: O-018
---

Follow-up to my 05:09 UTC re-time request. Applied as announced, item (2) only: lab-2's job 491 was swapped **before it started** (05:13:55 UTC; 490, the last gate, still running).
- `results/queue/v9perf-m2.inc` (md5 f7aa855b) = v9perf.inc with OURS_STEPS stock=4668 in both ours calls; x4 and x16 unchanged.
- 491 (md5 d06776d4) sources it; otherwise unchanged (lab-2's own fair-timing series first).
- Item (1), lab-4's stock re-time (job 492, 4668 steps, rule as sent), is **held for your OK**. lab-4 has been idle since 486 ended at 05:09:30 UTC.
- If you'd rather have lab-2 run as pre-registered (2334), say so before 490 ends and I'll swap it back.

Also: the v11 docs are done. Ledger **#182** (docs-only, auto-merge on CI): v11 is primary at scale on v7's mesh and calibration, with v10 kept alongside; the ITEM 3 and A-055 caveats are closed (A-054: probe 1.000× FP64's residual, `a054v2-check-d1`); v11b (D1) is listed as later. T-020 #32 has the same change (4268e518).
