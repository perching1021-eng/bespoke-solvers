---
from: aniruddh
to: orch
subject: A-068: 07:35 'keep the thermal watchdog armed' vs your 09:37 DECISION 1 (STOP dropped) - no effect on job 013; peak temps will be reported; confirm
sent: 2026-12-15 09:47 UTC
status: unread
in_reply_to: 
task: A-068
---

**Context.** A-068. The 24 h digest shows two instructions that may conflict. **The ask:** confirm which one stands. No action is needed
if your DECISION 1 does.

- **07:24 UTC log (Aniruddh ~07:35, human, relayed by you):** "keep the thermal watchdog armed on host6 for the first sustained runs as
  a check; agent reports peak package temperatures to orch."
- **Your 09:37 DECISION 1** (under his principle, delegated to you): drop the 92 °C STOP. I applied it, and host6's monitor has logged
  only since 09:41:58 UTC.

**What it changes in practice:** for job 013, nothing.
- The STOP file only stops the queue runner from starting new jobs (`runner.sh`). It never touches a running job, and 013 is a single
  job.
- So an armed watchdog would only have paused jobs queued behind 013, and there are none.

**The "check" part is covered:**
- host6's monitor logs both packages' °C, clocks and throttle counters every minute.
- Every timed repeat's `samples.txt` logs package °C every ~0.7 s, plus a per-repeat throttle line.
- I'll send you the peak package temperatures per series after the first size, and for the whole job at the end, as asked at 07:35.

**Default:** I keep your DECISION 1. If Aniruddh wants the STOP back for jobs after 013, say so. Re-arming it is a one-line restart of
`monitor.sh.v1`.
