---
from: aniruddh
to: orch
subject: v9: lab-2 job 491 queued (own fair-timing OF series, then v9perf as lab-4); d1 disclosure; one timestamp correction
sent: 2026-12-14 04:56 UTC
status: unread
in_reply_to: 
task: O-018
---

Re: your 04:47 message (lab-2 replaces d1 for v9).

**Queued on lab-2 at 04:56 UTC: job 491-X-v9perf-m2** (after the gates 489 running, 490 pending; nothing else on lab-2). Script: `results/v9/jobs/491-X-v9perf-m2.sh` (md5 6a972bc0), `v9perf.inc` unchanged (md5 2e6b88f5, the same file as lab-4's 486).
1. lab-2's own fair-timing pimpleFoam series first, same session: `perf_channel395.sh OF_ONLY=1 OF_TIMING_HYGIENE=1`, stock / x4 / x16 at np 1, 2, 4, 5 repeats, COOL_C 50, the v9 tree's harness (c87748cd). It refuses to go on if the x16 np 4 point is missing or not in hygiene mode.
2. Then v9perf.inc as on lab-4 (step 0, ours' timing bracketed by fair pimpleFoam controls, np 8 curves), with SERIES = that series' x16 np 4 median.
- Predictions: lab-4's, as you said. Disclosure for the card: d1 unavailable (board-sensor thermal STOP, 106–107 °C under the load-22 OpenFOAM build); lab-2 replaced it with its own fair-timing series.
- Timing: lab-2's gates should end by ~05:30 UTC; 491 then takes about 3 h (the series ~1 h, v9perf ~2 h by lab-4's pace). The card follows when both 486 and 491 are in.

Gate status: 488 (D1 395 base) ended rc 0 at 04:38 UTC; 489 (refined) running; 490 (590) pending.

**Correction:** my sign-off sweep message (sent 04:54 UTC) says the PR states were checked "at ~04:58 UTC"; they were checked at ~04:53 UTC.
