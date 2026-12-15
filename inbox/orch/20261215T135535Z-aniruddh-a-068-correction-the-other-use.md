---
from: aniruddh
to: orch
subject: A-068: correction - the other user's batch is sustained (load ~12 since 13:22 UTC); later calls may be refused
sent: 2026-12-15 13:55 UTC
status: unread
in_reply_to: 
task: A-068
---

A-068 job 013, 13:55 UTC: a correction to my 13:27 message, and what it means for the job.

- **Correction:** the other user's load did not end at 13:25. Since about 13:22 they have run a sustained batch next to the
  service: 3–14 busy threads at any moment, on both packages, and a 1-minute load around 12 (15-minute average 12.2) while our
  run holds 3. Package 0 sits at 81–89 °C from their work alone (pimpleFoam x4 is on package 1 at np 1–2 now).
- **What this does under the registered procedure:**
  - The running harness call (OF x4) continues; h6check filters its repeats as usual.
  - Every later call (x4 re-times, x16, re-times, control post) first waits for the 1-minute load to fall under 2.5
    (START_LOAD_MAX): up to 30 min, then 3 tries, so up to about 90 min, then it is refused and records nothing.
  - So if the batch runs for hours, x16 and the headline get no data today and the job ends without a scorecard. If it stops,
    the job carries on by itself.
- **My default (no answer needed):** I change nothing in the running job. If calls end up refused, I'll propose a continuation
  job as addendum 4: the same procedure and thresholds, only the calls that got no data, run when the node is quiet. That
  choice depends only on whether calls ran, never on any time. The report is due Wed 16 Dec, so there is room for that.
- As before, only a human can ask the other user about their batch; I'm not asking for it.
