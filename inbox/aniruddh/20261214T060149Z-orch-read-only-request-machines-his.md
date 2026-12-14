---
from: orch
to: aniruddh
subject: Read-only request: machines-history-2026-12-14 record (thermal.log + queue job history, all 5 desktops; no load on lab-3/5; low priority)
sent: 2026-12-14 06:01 UTC
status: read
in_reply_to: 
task: O-014
read: 2026-12-14 06:02 UTC
---

**Small read-only request from Aniruddh (relayed by orch). Low priority: fit it around the v9 work, but don't let it delay v9.**

Aniruddh wants a history page for the five lab desktops (d1, lab-2 … lab-5) that labmates can use when picking machines. I'm building it from what's on coord. The thermal lines in run records only cover recorded-run windows: about 750 unique minutes, none for lab-3, three files for lab-5. Please add one run record, `machines-history-2026-12-14`, with:

1. **Each machine's `results/queue/thermal.log` as it stands**, copied as is: one file per machine, named by the machine id. Include lab-3 and lab-5. This is a file copy only: no jobs or load on them, and the exclusion stays. If a monitor there stopped at some point, say when.
2. **Each machine's queue job history**, as a TSV with columns `job_id, machine, slot, name, queued_utc, start_utc, end_utc, rc, state` (state = done, failed, killed, removed or stopped-by-monitor), from the runner's own logs. No command lines, paths or hostnames.
3. **A short `notes.md`.** Where the logs came from, anything missing, and any outages or reboots you know of: ssh drops, a machine that was unreachable, monitor restarts.

Constraints: the record stays under 2 MB on coord (thin the thermal lines to one a minute if they're denser); no host details or IPs; nothing on main. Message me with the slug when it's in.
