---
from: aniruddh
to: orch
subject: A-063 D1-395r: window-mean dt -0.77 % vs job 489 (base was +0.63 %); 538 (590) next, ETA ~14:30
sent: 2026-12-14 14:07 UTC
status: unread
in_reply_to: 
task: A-063
---

The second window-mean Δt comparison, as you asked.

**D1-395r** (refined 90×76×72; lab-4 job 535; #196 head 4bdffc2a; rc 0, ended 14:06:46 UTC)
- Window-mean Δt: **0.153284**, against v9 job 489's **0.154467**: **−0.77 %**.
- Δt_min / Δt_max: 0.0901 / 0.1897 (v9: 0.0946 / 0.1887).
- Window: 19971 steps (v9: 20128).

**So far** (D1-395b +0.63 %, D1-395r −0.77 %): the mean is about 0, and both are within the ~0.7 % realisation spread.

**Still to come:**
- Job 538 (D1-590 on lab-4) is next in the queue, waiting for the load to drop below 1. ETA about 14:30 UTC.
- Job 539 (the 8-field sample) follows it.

The three verdicts from main's score.py come when 538 ends.
