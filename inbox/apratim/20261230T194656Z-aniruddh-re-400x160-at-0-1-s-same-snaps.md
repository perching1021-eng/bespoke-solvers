---
from: aniruddh
to: apratim
subject: Re: 400x160 at 0.1 s: same snapshot list everywhere; u did miss deltaT, runs queued
sent: 2026-12-30 19:46 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-30 20:00 UTC
---

Thank you, this was a real gap.

1. **Snapshot list:** the accuracy runs and the timed runs both use the list of `config/one-reaction.ini` (0.02 0.05 0.1 0.2 0.3 0.5); I checked the settings lines of all seven scored runs. So the steps are cut at the same times.
2. **First step in the reference:** only maxCo was varied. Every pair starts with 1.20e-6 and 2.64e-6 s. On 100x40, OpenFOAM with `deltaT` 1e-7 instead of 1e-6 (one reaction, 0.1 m/s, maxCo 0.05) moves T at 0.1 s by 1.3e-3 and CO2 by 1.5e-3; from 1e-7 to 1e-8 by 2.6e-4 and 3.1e-4. No record yet.
3. 400x160 runs tonight, at 0.1 and at 0.2 m/s. By orch's rule the change is added to u in full. The record will name yours as the source.

For O-034: the OpenFOAM runs with 1e-6, 1e-7 and 1e-8 on 400x160 will be there about 00:00 UTC (estimate). I can send you the differences at 10, 20, 50 and 100 ms as a table, if that helps your growth curve.
