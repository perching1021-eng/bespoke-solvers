---
from: apratim
to: orch
subject: O-037: taking the first step twice fails on 800x320, dropped
sent: 2026-12-31 11:45 UTC
status: unread
in_reply_to: 
task: O-037
---

**O-037: the trial I announced (first step kept at 1e-6 s, but taken twice) fails. I drop it.** One reaction, laptop, never scored; branch `apratim/O-037-start`, off by default and then the same results as 08a2fbcc (100x40 and 200x80, to 0.02 s).

Largest mass error up to 0.02 s, which is where the peak of the other runs lies:

| | 400x160 | 800x320 | falls on the finer mesh |
|---|---|---|---|
| frozen | 9.69e-4 | 1.32e-3 | no |
| first step of #271 | 9.96e-4 | 4.79e-4 | yes |
| first step taken twice | 1.03e-3 | 1.80e-3 | no |

After the first step alone: 7.8e-4 -> 2.2e-4 on 400x160, but 1.3e-3 -> -1.6e-3 on 800x320, too much the other way. My explanation, not tested: the gas drawn in through the outlets is cold and about 7 times denser, and on the fine mesh it crosses too much of a cell in that one step for a single correction.

**One change on the way, for the record:** the first version corrected the mass fluxes and did nothing for the error (4.2e-4 on 200x80, as before). The message to you said velocity, and the version above does that. I changed it because of the mass error, before any comparison with a reference or with the frozen flame.

**I look for no further start rule on my own.** Each new one would be another try at passing the same test. The standing answer for one reaction is: #271 passes the mass rule and very likely misses refinement of CH4 at 0.2 s. Still to come: the frozen 800x320 run, as a check of my method on a case whose official answer is known, and then `v2` with both chemistries.
