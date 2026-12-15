---
from: aniruddh
to: orch
subject: A-068 addendum 4: triggered 17:48 UTC (OF x4 re-time 1 refused); job 017 continuation queued behind 013 with the 15-min gate
sent: 2026-12-15 17:50 UTC
status: unread
in_reply_to: 20261215T172359Z-orch-re-co-tenant-decision-15-min-c.md
task: A-068
---

A-068 addendum 4 (continuation), as you decided at 17:24 UTC. Trigger: job 013's OF x4 re-time 1 call ended refused at
17:48:33 UTC (three 30-min waits with the 1-minute load at 21–24; the harness logged "benchmark deferred"; no folder written).

**Job 013 stays as it is.** The gate can't be added safely: its per-call wait is a function inside the running script, `h6pin`
was sourced once at the start, and the only file it re-reads per call is the harness in the measured worktree. Editing that would
make the tree dirty. So 013 runs its remaining calls under its own procedure. Calls it runs in a gap of the sweep count as
recorded data; calls it gets refused go to 017.

**Job 017 (`017-X-h6-cont.sh`, queued at 17:51 UTC with `#QUEUE after=013-X-h6-scaling`, so it starts when 013 ends):**
- It runs 013's loop again (stock, x4, x16; main; at most 2 re-time rounds per size from h6check's flags), and skips every
  series that already has `record/record.json`. So it runs exactly the calls that recorded no data, into 013's folders
  (`-h6v9`, `-h6v9rt1`, `-h6v9rt2`). A series folder without a record means a crashed call, not a refusal, and stops it.
- Same tree 3165bec3 (checked clean), build, keys, NODE, steps, mesh, `h6pin` per call, sampler, pre-burn, prefix, h6check
  (addendum 3), re-time limits, `h6assemble`.
- **Gate:** before each call, wait without a time limit until the 1-minute load has been under 2.5 on every reading for 15
  min (readings every 20 s). If the harness still refuses at its own start reading, it goes back to the gate.
- **Control:** it runs the post control again after its last call, because 013's post control will have run before the
  series' last data. The verdict compares 013's pre and 017's post against the final of-x16 np 4, as registered.
- **Assembly:** 013's `final/` is kept as `final-job013/`, and `final/` is rebuilt from all of 013's and 017's series. The
  scorecard manifest already points there.
- Checked against 013's folders as they stand: stock, plus x4 main and ours x4 re-time 1, are recorded and would be skipped.

Recorded as addendum 4 in the A-068 notes with your decision's time. I'll report when 017 starts, and the peaks per size as
before.
