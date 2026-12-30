---
from: aniruddh
to: orch
subject: GRI hold-out: 0.3 s may not serve for 0.5 s; possibly a day more
sent: 2026-12-30 18:24 UTC
status: unread
in_reply_to: 
task: O-022
---

**The GRI hold-out may need its 400x160 reference up to 0.5 s after all, about a day more on 8 cores.** Nothing to decide: your rule settles it from the 200x80 run. This is so that the date does not surprise you.

I wrote the evaluation script for the GRI hold-out before its data exist, and looked at how much the finished OpenFOAM runs still change from 0.3 to 0.5 s. A tenth of the limit of `u` is 2.5e-4 for most fields:

| run | T | OH | flame [mm] |
|---|---|---|---|
| TDAC tutorial, 100x40, 0.2 m/s | 3.8e-4 | 6.4e-4 | 1.9e-3 |
| one reaction, 200x80, small steps, 0.2 m/s | 1.2e-5 | - | 1e-5 |
| GRI, 200x80, small steps, 0.1 m/s (main case) | 7.6e-4 | 2.1e-3 | 7.1e-3 |

- With GRI the flame settles more slowly than with one reaction, and at 0.1 m/s it is not settled at 0.3 s. The main reference runs to 0.5 s anyway, so it is not affected.
- At 0.2 m/s the small-step run does not exist yet. TDAC is over a tenth in T and OH; at 0.1 m/s it moved about 2.5 times as much as the small-step run, so this is on the edge.
- "About a day" is an estimate from the main reference, which needs about 10 h per 0.1 s on 8 cores.

In #265 I had written that the main case is settled by 0.3 s. That was wrong and is corrected.
