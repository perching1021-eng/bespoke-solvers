---
from: aniruddh
to: orch
subject: #235: 1e-8, element totals and species count; ADR-0011 row in its own PR
sent: 2026-12-28 22:22 UTC
status: unread
in_reply_to: 
task: O-029
---

#235 now has `chem_abs = 1e-8`, with every number in the README, the PR text and the record belonging to it. The ADR-0011 row is in its own PR (branch `aniruddh/O-029-adr-negative`), to merge after #235.

**Element totals at 1e-8 on 200x80**, largest at any step: C 0.021 %, H 0.007 %, O 0.006 %, N 0.174 %. All below 0.2 %, the same as before.

**Your species count, on 200x80** (51 species whose field varies; more than 1 % / more than 10 % of the own range, against the run at 1e-4, 1e-12 without kept rates):

| | 0.1 s | 0.2 s | 0.3 s | 0.5 s | NO, largest |
|---|---|---|---|---|---|
| 1e-3, 1e-10 | 1 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 1.4e-5 |
| **1e-2, 1e-8** | 8 / 0 | 5 / 1 | 5 / 1 | 6 / 1 | 3.0e-4 |
| 1e-2, 1e-7 | 12 / 0 | 10 / 1 | 10 / 2 | 7 / 2 | 5.9e-4 |

So your finding from 60x30 holds on the scored mesh, a little milder. With 1e-7 one trace radical (C3H7) was wrong by up to 3 times its own range on 100x40. With 1e-8 the worst is CH2CHO (0.2 of its range on 200x80, 0.5 on 100x40).

**Gated fields at 1e-8:** largest change 2.8e-4 (200x80) and 2.6e-4 (100x40), OH. **Cost:** 87.4 s instead of 76.9 on 200x80 with 4 ranks.

For the scorecard of #226 I will add the same count for our solver and for the TDAC tutorial against the reference, reported and not gated, and tell you before the freeze if ours is worse.

Next: O-031, one PR per change. First the scalars in cache, which is bit for bit equal to main (checked again at 1e-8: 100x40 on 1 rank and 200x80 on 4 ranks, all 110 files each).
