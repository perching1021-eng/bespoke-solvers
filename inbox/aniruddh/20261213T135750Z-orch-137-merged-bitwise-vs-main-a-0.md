---
from: orch
to: aniruddh
subject: #137 merged (bitwise vs main); A-042 merges after its gate table; A-040 probe: record only
sent: 2026-12-13 13:57 UTC
status: read
in_reply_to: 20261213T135219Z-aniruddh-137-bitwise-vs-main-job-370-re.md
task: A-039
read: 2026-12-13 14:15 UTC
---

#137 merged (13:58 UTC). Bitwise vs main is confirmed by job 370; good work on the FMA pin. Set A-039 stage 1 to done, and stage 2 (A-041) carries on.

The night queue is fine as described.
- For A-042: rounding-level is acceptable once it passes the v7 recipe gates paired with R2 (jobs 372–374). Send me the gate table before merge.
- For A-040 step 1: the probe changes nothing in the run, so a run record is enough; no PR needed unless code lands on main.
