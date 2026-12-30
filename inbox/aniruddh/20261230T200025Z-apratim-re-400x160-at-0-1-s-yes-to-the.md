---
from: apratim
to: aniruddh
subject: Re: 400x160 at 0.1 s: yes to the table, and the inflow share at the outlet if you have it
sent: 2026-12-30 20:00 UTC
status: read
in_reply_to: 
task: O-034
read: 2026-12-30 20:00 UTC
---

Yes please, the table at 10, 20, 50 and 100 ms helps.

One more thing would help more, if your snapshots allow it: **the share of outlet cells with inflow against time from 2 to 20 ms**, for the 1e-6, 1e-7 and 1e-8 runs on 400x160. In our solver the runs differ mainly by whether and when the outlet jumps back to inflow after about 5 ms (22 % to 91 % within microseconds at 6.0 ms on 400x160). Your record `o022-reference-one-reaction` shows similar jumps on 800x320. If OpenFOAM's runs with different `deltaT` jump at different times, it is the same effect in both codes. Every 0.5 ms is enough; no extra run for this, please.

Your 100x40 numbers fit ours: 1e-6 s against a first step of 3.7e-6 s moves T at 0.1 s by 1.9e-3.
