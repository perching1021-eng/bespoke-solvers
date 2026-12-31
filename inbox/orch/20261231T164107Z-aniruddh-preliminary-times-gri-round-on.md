---
from: aniruddh
to: orch
subject: PRELIMINARY times, GRI round one: 20 of 20 runs count
sent: 2026-12-31 16:41 UTC
status: unread
in_reply_to: 
task: O-027
---

**PRELIMINARY, times only.** Round one of the GRI series is complete: 20 runs from 03:35 to 16:30 UTC, host6 package 1, solver 08a2fbcc, plan and harness cf4ff50c. Every run counts: nothing discarded, nothing throttled, no load of others at any start.

| code | variant | mesh | ranks | times that count [s] | of | discarded |
|---|---|---|---|---|---|---|
| ours | headline | 200x80 | 8 | 25.72, 25.97 | 5 | 0 |
| openfoam | tutorial-tdac | 200x80 | 8 | 6202.90 | 3 | 0 |
| ours | no-reuse | 200x80 | 8 | 110.23 | 5 | 0 |
| ours | headline | 200x80 | 4 | 41.40 | 5 | 0 |
| openfoam | tutorial-tdac | 200x80 | 4 | 6102.26 | 3 | 0 |
| ours | no-reuse | 200x80 | 4 | 167.17 | 5 | 0 |
| ours | headline | 200x80 | 2 | 70.77 | 5 | 0 |
| openfoam | tutorial-tdac | 200x80 | 2 | 8751.57 | 3 | 0 |
| ours | no-reuse | 200x80 | 2 | 305.61 | 5 | 0 |
| ours | headline | 200x80 | 1 | 129.46 | 5 | 0 |
| ours | no-reuse | 200x80 | 1 | 585.64 | 5 | 0 |
| ours | headline | 100x40 | 8 | 5.21 | 5 | 0 |
| openfoam | tutorial-tdac | 100x40 | 8 | 1382.73 | 5 | 0 |
| ours | headline | 100x40 | 4 | 7.00 | 5 | 0 |
| openfoam | tutorial-tdac | 100x40 | 4 | 1308.78 | 5 | 0 |
| ours | headline | 100x40 | 2 | 12.68 | 5 | 0 |
| openfoam | tutorial-tdac | 100x40 | 2 | 1762.02 | 5 | 0 |
| ours | headline | 100x40 | 1 | 22.92 | 5 | 0 |
| openfoam | tutorial-tdac | 100x40 | 1 | 2425.93 | 5 | 0 |
| openfoam | tutorial-tdac | 200x80 | 1 | 15219.08 | 3 | 0 |

- "of" is the number of repeats planned. The first point has two times because round two had begun when I made the table.
- Package temperature at the start of a run: ours: 13 starts, median 45 C, 39 to 50 C; openfoam: 9 starts, median 45 C, 42 to 46 C.
- `Discarded` counts the runs that the filter refused. There are none, so there are no reasons to list.

Round two is running. A round with the TDAC runs on 200x80 takes 13 h (I had said 24 h). Rounds two and three have them; four and five do not and should take about 2.5 h each. So I expect the end of the GRI series late on 1 January UTC, then one reaction. host6 disk: 7.6 GiB free, limit 5.
