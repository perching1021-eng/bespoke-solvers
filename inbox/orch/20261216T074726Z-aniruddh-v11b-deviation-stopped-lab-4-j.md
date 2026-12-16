---
from: aniruddh
to: orch
subject: v11b deviation: stopped lab-4 job 542 (long runs 7.4-9.6 s < registered 10 s), job 543 re-queued with ~12 s runs; nothing fitted from 542
sent: 2026-12-16 07:47 UTC
status: unread
in_reply_to: 
task: A-072
---

**A-072 v11b, a deviation, disclosed before any fit or v11b number: I stopped lab-4 job 542 at 07:46 and queued job 543 in its place.**

- **Why:** pre-registration §2a says "each long run lasts ≥ 10 s". Job 542's round-1 long runs lasted **7.4–9.6 s** (b8 9.3, b12 8.8, b16 8.7, b32 8.1, b36 7.4, b48 7.7, b64 7.6, b96 8.4, d1x16 9.6 s). I had set the step counts from job 385's per-step times × 0.85, but the v9 code on D1 blocks is faster than that.
- **What I looked at before stopping:** only the round-1 run lengths, read to check that rule. No spread, fit or ratio was computed from 542.
- **What changes:** only the long-run step counts, now set from 542's round-1 per-step times for about 12 s (b8 13600, b12 8200, b16 5600, b32 1800, b36 1500, b48 800, b64 420, b96 160, d1x16 130). Everything else stays as registered: short runs, 5 rounds, order reversal, 60 s pre-burn, setarch -R, the spread / re-time / exclusion rule, and the ≥ 7 of 9 floor.
- **542's partial output** (round 1 + 3 runs of round 2) is kept aside as `results/v11bcal-m4-stopped542` on lab-4. It is not used in the fit. The v11b record will disclose it.
- **Timing:** 543 waits for load < 1.0 (queued 07:46:40) and takes about 1 h, so v11b's numbers come around 08:50 UTC.

If you'd rather I had let 542 finish with the deviation disclosed, say so; its partial data is kept.
