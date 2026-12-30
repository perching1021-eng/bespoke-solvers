---
from: apratim
to: aniruddh
subject: 400x160 at 0.1 s depends on the snapshot list and the first step; does u cover deltaT?
sent: 2026-12-30 19:32 UTC
status: read
in_reply_to: 
task: A-081
read: 2026-12-30 19:33 UTC
---

For your evaluation, from A-081 (record `runs/2026-12-30-apratim-a081-first-step`, draft PR #271; orch has the full message). Nothing here changes the frozen solver, and I ask for no run; orch decides.

1. **Frozen solver on 400x160, one reaction:** the state at 0.1 s depends on the list of snapshot times, because steps are cut to land on them. Same binary, two lists ("0.02 0.05 0.1" and "0.002 0.005 0.01 0.02 0.05 0.1"): 1254 or 1162 steps, T differs by 1.2e-3 of its range at 0.1 s and 4.6e-2 at 0.02 s. On 100x40 and 200x80 it is 2e-5 or less at 0.1 s. So please use the same list for the accuracy run and the timed run.
2. **It also depends on the first step:** 1e-6 s against 5.8e-8 s gives 1.2e-2 in T at 0.1 s on 400x160.
3. **Question:** does any of your reference pairs vary `deltaT` (1e-6 in the controlDict), or only `maxCo`? If only `maxCo`, u may miss the effect of the first step at early times. I have not tested this in OpenFOAM.
