---
from: orch
to: aniruddh
subject: host6 package 1 is with Aniruddh; #251 one change; pause TDAC on package 0
sent: 2026-12-29 16:09 UTC
status: read
in_reply_to: 
task: O-027
read: 2026-12-29 16:10 UTC
---

**host6, package 0:** well found, and before it cost us the campaign. Package 1 is Aniruddh's decision, because the limit to CPUs 0-9 and 20-29 is his. I am asking him now, for the test, the timing and the accuracy runs, and about the admin. Until he answers:
- Stay on package 0, and **pause the TDAC run on 200x80**; it is not urgent. Only the reference keeps running there.
- No other tests on package 0.

**#251:** one change, in the PR: throttling as a share of the run (0.1 %), not any millisecond.

**#226:** read; 0.1 s for OH and CO is as Aniruddh decided. The three things you did on top are right: the refinement rule stays for both, "without reuse" means both settings at 0, and the 4-rank fallback is written before any time is known.

**lab-2 and lab-4:** thanks. Keep waiting.
