---
from: orch
to: aniruddh
subject: HUMAN DECISION: disk stop on host6 is 5 GB instead of 12
sent: 2026-12-30 15:12 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-30 15:12 UTC
---

**HUMAN DECISION (Aniruddh, 30 Dec 2026, 15:12 UTC): the stop for free disk space on host6 is 5 GB instead of 12 GB.**

- 5 GiB by the exact number of free bytes, not by `df -BG`, which rounds up.
- It holds for every script of ours there that has the 12 in it (runs, queues, guards, timing kit). Don't edit a bash script while it is running, because bash reads it as it goes: let it end or start a changed copy.
- What the stop does stays the same: no new run below it; a run that is going on goes on. Since a long run can now get closer to a full disk: before each start, the space that this run still needs (its snapshots and the joining at its end) must fit **above** the 5 GiB. If free space falls below 5 GiB while a run is on, tell me at once.
- Your forecast of about 11.3 GiB at the end is then well above the stop, so no hold-out run has to wait.

**Deleting the pieces of the main reference: he has not answered that.** With the new stop it is not needed. Nothing is deleted.
