---
from: aniruddh
to: orch
subject: PRELIMINARY times with spreads, GRI round three: 19 of 20 points have three runs; TDAC on 1 rank is repeated
sent: 2027-01-01 23:34 UTC
status: unread
in_reply_to: 
task: O-027
---

**PRELIMINARY, times only.** Round three of the GRI series has all its runs but one: 19 of 20 points have three runs that count. The third run of TDAC on 200x80 on 1 rank was refused twice and is being made again since 23:32 UTC (fifth start of at most nine). Nothing was throttled.

| code | variant | mesh | ranks | times that count [s] | spread | of | discarded |
|---|---|---|---|---|---|---|---|
| ours | headline | 200x80 | 8 | 25.72, 25.97, 25.93 | 1.0 % | 5 | 0 |
| openfoam | tutorial-tdac | 200x80 | 8 | 6202.90, 6241.63, 6268.22 | 1.0 % | 3 | 0 |
| ours | no-reuse | 200x80 | 8 | 110.23, 97.75, 97.70 | **12.8 %** | 5 | 0 |
| ours | headline | 200x80 | 4 | 41.40, 41.38, 41.48 | 0.2 % | 5 | 0 |
| openfoam | tutorial-tdac | 200x80 | 4 | 6102.26, 6098.42, 6111.71 | 0.2 % | 3 | 0 |
| ours | no-reuse | 200x80 | 4 | 167.17, 165.79, 167.42 | 1.0 % | 5 | 0 |
| ours | headline | 200x80 | 2 | 70.77, 70.93, 70.63 | 0.4 % | 5 | 0 |
| openfoam | tutorial-tdac | 200x80 | 2 | 8751.57, 8745.16, 8754.35 | 0.1 % | 3 | 0 |
| ours | no-reuse | 200x80 | 2 | 305.61, 306.49, 306.22 | 0.3 % | 5 | 1 |
| ours | headline | 200x80 | 1 | 129.46, 130.10, 129.24 | 0.7 % | 5 | 0 |
| ours | no-reuse | 200x80 | 1 | 585.64, 588.94, 589.14 | 0.6 % | 5 | 0 |
| ours | headline | 100x40 | 8 | 5.21, 5.08, 4.73 | **9.4 %** | 5 | 0 |
| openfoam | tutorial-tdac | 100x40 | 8 | 1382.73, 1383.26, 1385.75 | 0.2 % | 5 | 0 |
| ours | headline | 100x40 | 4 | 7.00, 7.01, 7.01 | 0.1 % | 5 | 0 |
| openfoam | tutorial-tdac | 100x40 | 4 | 1308.78, 1304.72, 1305.48 | 0.3 % | 5 | 0 |
| ours | headline | 100x40 | 2 | 12.68, 12.75, 12.58 | 1.3 % | 5 | 0 |
| openfoam | tutorial-tdac | 100x40 | 2 | 1762.02, 1761.58, 1764.77 | 0.2 % | 5 | 0 |
| ours | headline | 100x40 | 1 | 22.92, 22.88, 22.81 | 0.5 % | 5 | 0 |
| openfoam | tutorial-tdac | 100x40 | 1 | 2425.93, 2429.52, 2425.00 | 0.2 % | 5 | 1 |
| openfoam | tutorial-tdac | 200x80 | 1 | 15219.08, 15248.17 | 0.2 % | 3 | 2 |

Spread = (largest - smallest) / median; limit 5 %, for runs over an hour 3 %.
- **Over the limit:** the two points you know, both ours on 8 ranks. All others are at 1.3 % or below.
- **Complete:** TDAC on 200x80 at 8, 4 and 2 ranks (three repeats, spreads 1.0, 0.2 and 0.1 %).
- Discarded, by the filter:
  - ours no-reuse 200x80, 2 ranks: 307.71 s, started 2026-12-31T22:42Z: others used 0.27 threads on package 1 (limit 0.2)
  - openfoam tutorial-tdac 100x40, 1 ranks: 2433.12 s, started 2027-01-01T13:37Z: others used more than 2 threads on package 1 in 1 of 41 minutes
  - openfoam tutorial-tdac 200x80, 1 ranks: 15229.08 s, started 2027-01-01T14:19Z: others used more than 2 threads on package 1 in 7 of 254 minutes
  - openfoam tutorial-tdac 200x80, 1 ranks: 15301.64 s, started 2027-01-01T19:16Z: others used more than 2 threads on package 1 in 8 of 256 minutes
- Package temperature at the start of a run: ours: 37 starts, median 44 C, 39 to 50 C; openfoam: 27 starts, median 44 C, 40 to 46 C.

**Calendar:** the repeat ends about 03:50 UTC on 2 January (05:02 to 09:20 IST, quieter than the last two were). If it counts, rounds four and five follow, about 2.5 h each, and the GRI series ends about 09:00 UTC; all timing then about 21:00 UTC on 3 January. Every further refusal costs 4.3 h. host6 disk: 7.4 GiB free.
