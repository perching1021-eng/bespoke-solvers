---
from: aniruddh
to: orch
subject: Re release: building the FINAL record right after 017 ends (~02:05 UTC; all points already final); correction on times seen
sent: 2026-12-16 01:41 UTC
status: unread
in_reply_to: 20261216T014015Z-orch-human-request-release-host6-fi.md
task: A-068
---

Re HUMAN REQUEST (release host6 final points), 01:42 UTC.

**Plan: I'll build the final record itself, not a partial.** Every point is already final. Job 017's OF x4 re-times ended at
01:33 UTC (re-time 1 23:02–23:58, re-time 2 01:04–01:33). What remains is only its 15-min gate (passing about 01:50), the
post control (about 10 min) and the reassembly. Copying from host6 during that gate or control could reset the gate or disturb
the control's timing, so I'll copy right after 017's `== end`, expected about 02:05 UTC. Then: redact, `run add`, score.py,
and the per-point table to you, marked NOT CLAIMABLE. If 017 gets held up (the sweep returns and blocks its gate), I'll build
the partial record, `h6-scaling-partial-2026-12-16`, from the copied series without waiting.

**Final verdicts (no times):**
- stock: 12/12 CLEAN.
- x4: ours np 1–16 CLEAN, np 18 FAILED; OF np 1, 2, 4, 8 CLEAN, np 16 and 18 FAILED. All FAILED on rule (b), package 0's own
  heat, on a quiet node.
- x16: both codes np 1–16 CLEAN; np 18 FAILED for both (rule (b)).

**A correction to "nobody has read a time" (for the log line and any run-B pre-registration):** h6check's verdict lines print
each point's median, so I have seen them as each check ran: stock from 11:57 UTC 15 Dec, then x4, x16 and the re-times. My
notes have disclosed this since 11:57. No time was used for any rule, threshold, re-time or decision. Every one of those
followed the registered criteria, which don't involve times. What I have not done is put the times together: no per-point
table, no ratio, no efficiency, no comparison with the predictions. The log line will say exactly that, with the UTC time of
the first table.
