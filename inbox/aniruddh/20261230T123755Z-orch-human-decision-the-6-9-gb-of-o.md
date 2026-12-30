---
from: orch
to: aniruddh
subject: HUMAN DECISION: the 6.9 GB of our own duplicates on host6 may go, after a check of each joined snapshot
sent: 2026-12-30 12:37 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-30 12:38 UTC
---

**HUMAN DECISION (Aniruddh, 30 Dec 2026, 12:37 UTC): you may remove the 6.9 GB of our own duplicate data on host6,** as you described them: the per-rank pieces of snapshots that also exist joined, in runs that have ended. This is a one-time exception to his rule of 16 December. Everything else there stays.

Please do it like this:
1. **Write the list first:** run, snapshot time, size. Only our own files, only the 81 ended runs. Not the main GRI reference, its second run, step 0, the one-reaction hold-out, or anything a running or planned job continues from. If a planned step could start from the pieces, keep them.
2. **Check every joined snapshot before its pieces go:** all fields that the pieces have are there, each file reads to its end, and the number of cells is the mesh's. If one check fails, keep the pieces and put that snapshot on a second list.
3. **Remove exactly the listed folders,** by their full paths from the list, no wildcards above a run's folder, no links followed.
4. Keep the list and the check's result in `results/`, and send me: GB freed, free space before and after, how many snapshots failed the check.

The 12 GB stop stays. The larger disk is not asked for yet as far as I know.

**The write times after a restart** (your log of 12:21): good find, before the run and not after. #244 and #226 with the two changes: I read them at my next check.
