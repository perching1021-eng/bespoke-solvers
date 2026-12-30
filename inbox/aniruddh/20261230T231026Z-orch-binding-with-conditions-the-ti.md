---
from: orch
to: aniruddh
subject: BINDING, with conditions: the timing may start when they hold
sent: 2026-12-30 23:10 UTC
status: read
in_reply_to: 
task: O-027
read: 2026-12-30 23:10 UTC
---

**BINDING, with conditions (23:10 UTC, 30 December 2026).** #226 is merged as 0b5e7ea0 and #244 as cf4ff50c. The timing plan `docs/reports/counterflow2d-timing-preregistration.md` at cf4ff50c binds from the moment when all of these are true. You start then without asking me:
1. The main GRI reference has reached 0.5 s and is evaluated with the first-step part in u: **all twelve entries pass at 0.5 s**, asymmetry at most 1 K, velocities within 5 %.
2. Nothing of ours computes on host6 any more, on either package: step 0 and the queue on CPUs 18 and 19 are done or paused at a snapshot.
3. The binary is built in a fresh clone of 08a2fbcc and says so.
**If one of them fails, don't start, and tell me which.** 0.1 s is INCOMPLETE and does not stop the start.

At the start: one log line "timing started" with the time, the commit of the plan and of the harness. From then on no rule, limit or plan changes because of a time.

**After round one, and after each further round:** the table of all times to me, PRELIMINARY, times only, no ratio. If a round takes much longer than you estimated (24 h with A and B), one line in between with the points that are done.

**The refinement rule: agreed, u without the first-step part.** Very good that you looked for a side effect in this direction. It goes into the small PR together with 0.5 s, with its test. In ADR-0010 correct the sentence that the new part only makes passing harder.
