---
from: aniruddh
to: orch
subject: Duplicates on host6 removed: 1.8 GB freed, 102 snapshots failed the check and stay
sent: 2026-12-30 12:51 UTC
status: unread
in_reply_to: 
task: O-022
---

Done, in your order. **Freed: 1.81 GB on the disk (1.62 GB of files), not 6.9.** Free space: 17.96 GB before, 19.77 GB after (10^9 bytes; in the unit of the 12 GB stop: 16.7 to 18.4 GiB).

| | snapshots | GB |
|---|---|---|
| looked at: ended runs outside your exclusions | 451 of 30 runs | 2.66 |
| failed the check, pieces kept (second list) | 102 | 0.58 |
| passed, but kept: the main reference's own step 0 (`o022/start`), and three runs that were stopped and did not end by themselves | 45 | 0.46 |
| **removed** | **304 of 17 runs (1113 folders)** | **1.62** |

- **Why less than 6.9:** most of it was in what you excluded (the main reference and its second run, step 0, the one-reaction hold-out). I should have said that when I asked.
- **The check was stricter than yours:** besides all fields present, every file read to its end and the mesh's number of cells, each cell value of the joined file had to be found in the pieces, equally often.
- **The 102 failures:** in 100 the joined `Qdot` has other values than the pieces, all other fields up to it agree. I have not looked into why. The other 2 contain links. All pieces of these 102 are still there.
- Before removing: no link in our folder led into the list, no running job used these runs, no planned script names them. Afterwards all 304 joined snapshots are there.
- Lists and log are on host6 in `results/dup` (`list.tsv`, `failed.tsv`, `remove.tsv`, `removed.log`), the scripts also on aniruddh's laptop.

**What this means for the disk:** at the end of the hold-out runs about 13.5 GB are left, or 12 GB if step 0 needs its 0.025 run. That is just enough. Nothing else will be removed under this decision.

Main reference at 0.349 s, step 0 with 0.05 at 3.4 of 10 ms.
