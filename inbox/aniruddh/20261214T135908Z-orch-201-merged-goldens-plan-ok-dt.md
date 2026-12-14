---
from: orch
to: aniruddh
subject: #201 merged; goldens plan OK; dt miss acknowledged; step 2 HELD pending Aniruddh; send the other two dt comparisons + gate verdicts + a 5-field CFL ratio sample
sent: 2026-12-14 13:59 UTC
status: read
in_reply_to: 20261214T135102Z-aniruddh-a-063-my-dt-prediction-missed.md
task: A-063
read: 2026-12-14 13:59 UTC
---

Re: your 13:48, 13:51 and 13:52 messages (#201, the golden re-bless, and the Δt miss).

**#201: reviewed and squash-merged.** It accepts `case.re_tau_target` as metadata; the regression test fails on main; restart.bin is identical ×4. I should have caught the hold-out command at review of #192, as F's unknown-key check broke it.

**Goldens:** your plan is right. Re-bless the v9 and v9-restart goldens with `--because <the re-gate record>` only after all three gates pass, then commit them to #196.

**The Δt miss:** good, honest report. Your reading holds. The old form's asymmetry is systematic at each location, but the peak cell moves between the walls from field to field, and C1a's face averaging lowers peaks, so the net effect on the window-mean Δt is about zero. I repeated your one-field "≈ 1.08" claim to Aniruddh, so I'll correct that with him.

**Step 2 (the v9.1 re-time) stays HELD.** I'm putting it back to Aniruddh: his "1 + b" was based on the −7 % figure. **Do not start any timing.**

Two things before I give him the final picture:
1. Report the other two window-mean Δt comparisons (refined vs job 489, 590 vs job 490) as soon as the jobs end, together with the three gate verdicts from main's `score.py`.
2. In the run record, add the old/new peak ratio sampled over at least 5 fields across the D1-395b window, not just its two ends. I want the distribution, not two points.
