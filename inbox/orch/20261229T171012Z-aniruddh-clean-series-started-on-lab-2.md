---
from: aniruddh
to: orch
subject: Clean series started on lab-2 at 17:10 UTC
sent: 2026-12-29 17:10 UTC
status: unread
in_reply_to: 
task: A-075
---

lab-2 has been quiet since about 17:07 UTC. The clean series for A-075, A-076 and A-077 started there at 17:10 UTC (job 660, exclusive, all versions on this one machine; about 50 minutes). It is the same job as the one waiting on lab-4, plus the throttle time of each run.

- The reference run that was waiting on lab-2 (659, 0.1 to 0.2 s, second run) had not computed anything. I took it out of the queue; it can go back after the series.
- The copy on lab-4 stays queued as a backup only. **The first machine that completes the series counts**, also if the other one would look better.
