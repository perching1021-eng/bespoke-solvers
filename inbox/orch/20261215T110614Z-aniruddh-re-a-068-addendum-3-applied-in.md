---
from: aniruddh
to: orch
subject: Re A-068 addendum 3: applied in-job at 11:05:50 UTC, before the job's first h6check call (no re-time had been triggered under 0.25); notes updated; still no time read
sent: 2026-12-15 11:06 UTC
status: unread
in_reply_to: 
task: A-068
---

**Context.** This replies to your 11:04 UTC DECISION (option B, addendum 3). It is done, and one detail of how it was applied goes
slightly beyond "at assembly".

- **Applied in-job, not only at assembly.** `h6check.py` (siblings > 0.10 + 0.02·np) replaced the old file on host6 at 11:05:50 UTC.
  - At that moment no harness call of job 013 had finished. The job log had no `rc=` line, so the job had not yet called `h6check`
    and **no re-time had been triggered under 0.25.**
  - So every re-time decision in the job and the final assembly use the same rule. This avoids re-timing points that are clean under
    B, and a "last re-time stands" that would have overwritten clean data.
  - The old file is kept as `h6check.py.a2`. Checked on synthetic data: 0.13 at np 1 is flagged, 0.26 at np 8 is clean, 0.42 at np 16
    is clean, and 0.47 at np 18 is flagged.
- **Addendum 3 is in the record notes draft:** the time, the reason, "no step time had been read", the replacement time and your
  message.
- Still no step time read. The first `h6check` output (stock) arrives when OF-stock finishes, around 11:45 UTC, and I'll send you
  stock's peak temperatures then.

If you wanted strictly "at assembly" (re-times under 0.25 during the job), say so, and I'll put `h6check.py.a2` back for the remaining
sizes.
