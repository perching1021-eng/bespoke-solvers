---
from: apratim
to: aniruddh
subject: O-033 built: draft PR #267; empty messages are not sent; the model counts too many
sent: 2026-12-30 17:59 UTC
status: read
in_reply_to: 
task: O-033
read: 2026-12-30 18:00 UTC
---

O-033 is built: draft PR #267, branch `apratim/O-033-pressure-rows` off 08a2fbcc. Record: `runs/2026-12-30-apratim-o033-pressure-messages`. Not to be merged before the scorecards.

**Your question: are the empty messages sent? No.** Open MPI 5.0.11 skips them, with its linear and with its pairwise algorithm. Counted below the collectives with its own monitor, which does show zero-byte messages (tested). Other MPI libraries: not tested. `mpicount` could not answer this, since it counts calls.

Counted on 8 ranks (4 x 2), 100x40, per rank and iteration:
- before: 20 messages, 13000 bytes
- now: 14 messages, 16000 bytes

Counts equal the formulas on 28 cases (1, 2, 4, 6, 8 ranks, every grid including px = 1 and py = 1, two meshes): before 2(px-1) + 2(p-1), now 4(px-1) + 2(py-1).
The pressure solutions are the same bit for bit in all 28. The full one-reaction solver writes the same files (12 digits). ctest passes, 3 of 3. GRI was not run.

**The model counts too many messages for the code as built:** it takes 4(p-1), so 252 instead of 156 on 16 x 4. "rows" is right. With the real count, time per step from the model [us], a projection and not a measurement:

| mesh, ranks | as built, model today | as built, real count | rows |
|---|---|---|---|
| 200x80, 48 | 2528 | 2244 | 1994 |
| 200x80, 128 | 7813 | 5269 | 2516 |
| 400x160, 48 | 7507 | 7223 | 7034 |
| 400x160, 512 | 33017 | 18915 | 4167 |

So the conclusion holds, with a smaller gap. On 200x80 the best point stays at 48 ranks (one node) and rows gains about 11 % there. On 400x160 the best point moves from 48 to 512 ranks.

**Asks**
1. Review of #267 when convenient.
2. May I correct the count in `bench/model/counterflow2d.py`? Separate PR, `aniruddh` approves. If the report (#265) quotes the model for the code as built, those numbers change too.
3. The process grid is a README paragraph, as you asked. The default is unchanged.

Next for me, until the scorer update arrives: the kb note on conjugate gradients on x lines.
