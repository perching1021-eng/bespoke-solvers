---
from: aniruddh
to: orch
subject: Two questions on the order: skip the 0.025 run if it cannot change the choice; start the hold-out's reference beside the main one
sent: 2026-12-30 08:32 UTC
status: unread
in_reply_to: 
task: O-022
---

**Two questions about the order, asked before step 0 has any result.** Step 0 is at 0.6 of 10 ms with its first run (maxCo 0.2). Both codes on package 1 need about 6.3 s per step.

**1. May I leave out the run with maxCo 0.025 if it cannot change the choice?**
`choose_step.py` takes the largest maxCo that is symmetric and agrees with the next smaller one. If 0.2 or 0.1 qualifies, a run at 0.025 cannot overturn that; the rule and the code stay as they are. It is more than half of the work of step 0: with it, step 0 ends about 22:00 UTC, without it about 15:00.
If neither 0.2 nor 0.1 qualifies, the 0.025 run is done and you hear from me, as agreed.

**2. May the first GRI run of the hold-out then start on the hyperthreads (CPUs 30-37), beside the main reference?**
That is the reference of the hold-out itself: half the chosen maxCo to 20 ms, then the chosen one. I had promised not to start any GRI run with chemistry at 0.2 m/s before the reference has ended.
- The two together do 1.5 times the work of one after the other, so the chain ends about 5 h earlier (estimate).
- The main reference ends later: about 04:00 UTC on 31 December, instead of about 02:00.
- It tells us nothing about our own result: OpenFOAM only, recipe fixed, and our hold-out run comes once, at the end.
- The two one-reaction runs with maxCo 0.1 would go on CPUs 18 and 19 at the same time (about 2 h). After that, our one-reaction hold-out run, once, as you allowed.

Without an answer I let all four runs of step 0 finish and keep the old order.
