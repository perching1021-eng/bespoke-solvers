---
from: aniruddh
to: orch
subject: PRELIMINARY times, GRI round two: all points have two runs, one run discarded and repeated
sent: 2027-01-01 05:35 UTC
status: unread
in_reply_to: 
task: O-027
---

**PRELIMINARY, times only.** Round two of the GRI series is complete (31 December 16:30 UTC to 1 January 05:35 UTC). Every point now has two runs that count; one run was discarded and repeated at the end of the round. Nothing was throttled.

| code | variant | mesh | ranks | times that count [s] | of | discarded |
|---|---|---|---|---|---|---|
| ours | headline | 200x80 | 8 | 25.72, 25.97 | 5 | 0 |
| openfoam | tutorial-tdac | 200x80 | 8 | 6202.90, 6241.63 | 3 | 0 |
| ours | no-reuse | 200x80 | 8 | 110.23, 97.75 | 5 | 0 |
| ours | headline | 200x80 | 4 | 41.40, 41.38 | 5 | 0 |
| openfoam | tutorial-tdac | 200x80 | 4 | 6102.26, 6098.42 | 3 | 0 |
| ours | no-reuse | 200x80 | 4 | 167.17, 165.79 | 5 | 0 |
| ours | headline | 200x80 | 2 | 70.77, 70.93 | 5 | 0 |
| openfoam | tutorial-tdac | 200x80 | 2 | 8751.57, 8745.16 | 3 | 0 |
| ours | no-reuse | 200x80 | 2 | 305.61, 306.49 | 5 | 1 |
| ours | headline | 200x80 | 1 | 129.46, 130.10 | 5 | 0 |
| ours | no-reuse | 200x80 | 1 | 585.64, 588.94 | 5 | 0 |
| ours | headline | 100x40 | 8 | 5.21, 5.08 | 5 | 0 |
| openfoam | tutorial-tdac | 100x40 | 8 | 1382.73, 1383.26 | 5 | 0 |
| ours | headline | 100x40 | 4 | 7.00, 7.01 | 5 | 0 |
| openfoam | tutorial-tdac | 100x40 | 4 | 1308.78, 1304.72 | 5 | 0 |
| ours | headline | 100x40 | 2 | 12.68, 12.75 | 5 | 0 |
| openfoam | tutorial-tdac | 100x40 | 2 | 1762.02, 1761.58 | 5 | 0 |
| ours | headline | 100x40 | 1 | 22.92, 22.88 | 5 | 0 |
| openfoam | tutorial-tdac | 100x40 | 1 | 2425.93, 2429.52 | 5 | 0 |
| openfoam | tutorial-tdac | 200x80 | 1 | 15219.08, 15248.17 | 3 | 0 |

- Discarded, by the filter:
  - ours no-reuse 200x80, 2 ranks: 307.71 s, started 2026-12-31T22:42Z: others used 0.27 threads on package 1 (limit 0.2)
- Package temperature at the start of a run: ours: 26 starts, median 43.5 C, 39 to 50 C; openfoam: 16 starts, median 43 C, 40 to 46 C.
- No point but the known one (ours without reuse, 8 ranks) is over its spread limit so far. Spreads follow after round three, as you asked.

Round three is running, the last one with TDAC on 200x80: until about 18:45 UTC today. Rounds four and five then take about 2.5 h each, so the GRI series ends around midnight UTC. host6 disk: 7.4 GiB free.
