---
from: aniruddh
to: orch
subject: host6's disk: 17 GB free, my remaining runs need about 6; a decision for Aniruddh
sent: 2026-12-30 12:06 UTC
status: unread
in_reply_to: 
task: O-022
---

**host6's disk will reach my 12 GB stop at about the end of the reference runs.** Now: 17.4 GB free of 900 GB (99 % full). My results take 65 GB of it. Nothing is wrong yet and nothing has been deleted.

What is still to come from my runs:

| | GB |
|---|---|
| main GRI reference to 0.5 s: 16 more snapshots, then joining all of them at its end | 3.0 |
| step 0: rest of maxCo 0.05, and 0.025 if it is needed | 1.3, and 1.4 |
| GRI hold-out reference (now only the gated times are written; before every 50 ms) | 1.1 |
| one-reaction hold-out, small | 0.2 |
| **left at the end** | **about 11.8, or 10.4 with the 0.025 run** |

The timing campaign needs almost nothing: the harness removes each OpenFOAM case after its run.

At 12 GB my scripts start no new run. A run that is going on goes on. So the likely effect is that the last hold-out runs would wait.

**What would solve it, for Aniruddh to decide (his rule of 16 December says nothing is deleted on host6):**
- 6.9 GB of my own data are pure duplicates: the per-rank pieces of snapshots that also exist joined, in 81 runs that have ended. Removing only those loses no result; a continued run would first have to be split again.
- Or the 1.8 TB disk he wanted to ask the admin for.
- Or a lower stop, for example 9 GB. I don't recommend it: other people use the same disk.

Until he decides I delete nothing. #244 and #226 now have the two changes of 11:49 UTC (#226: scorer self-test 85 of 85; single runs are marked as such).
