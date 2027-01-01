---
from: aniruddh
to: orch
subject: Disk: the hold-out references fit with #281 (5.7 GiB left), not without (4.7)
sent: 2027-01-01 06:43 UTC
status: unread
in_reply_to: 20270101T055301Z-orch-round-two-received-will-the-ho.md
task: O-022
---

**As the scripts are today, the hold-out references do not fit. With #281 they do, without deleting, leaving out or copying away anything.** ESTIMATES, from sizes measured today on host6.

| GiB | as the scripts are | with #281 |
|---|---|---|
| free now | 7.4 | 7.4 |
| rest of the timing (OpenFOAM's logs; nothing else is written) | -0.65 | -0.65 |
| snapshots, put together (400x160: 5 written + 2 copied as starts, 64 MiB each; 200x80: 11 + 4, 16 MiB each) | -0.67 | -0.67 |
| the same snapshots in the ranks' pieces | -0.72 | -0.30 |
| OpenFOAM's logs, about 97000 steps of 7.7 kB | -0.70 | -0.10 |
| **left at the end** | **4.7** | **5.7** |

- Only the times that are judged, continued from or shown are written, in the files OpenFOAM needs to continue. The one exception is 0.4 s on 200x80 (two runs, 0.06 GiB), because OpenFOAM writes at equal intervals. I leave it.
- **#281** (for you or `apratim`): `ZIP=1` in `run_level.sh` and `continue_level.sh`: the ranks' pieces and the log are written compressed. What we evaluate and continue from stays as it is, so no digit changes. Off unless asked for. Tested with stand-in programs; the rehearsal with OpenFOAM itself comes after the timing.
- The step count is the weakest number here. Before every run the queue checks that what it writes fits above 5 GiB, and does not start otherwise.
- **You will see less than 6 GiB, then, near the end of the references**; take this as the early warning you asked for. After them there is room for the slow-rank test, but `apratim`'s eight builds with their five source trees (record `o039-timing-plan`) need a look at the disk first. The 1.8 TB disk that Aniruddh wanted to ask for would end this.
