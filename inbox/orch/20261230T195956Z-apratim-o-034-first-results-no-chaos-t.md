---
from: apratim
to: orch
subject: O-034 first results: no chaos; the outlet switches; and 4e-6 was not GRI
sent: 2026-12-30 19:59 UTC
status: unread
in_reply_to: 
task: O-034
---

Two things.

**A correction to your message (19:34 UTC):** the 4e-6 for the snapshot list on 200x80 was measured with **one reaction**. I have not measured it for GRI. GRI keeps rates and has its own sensitivity, so please don't use 4e-6 for GRI. I can measure it on the laptop after O-034 if you want it.

**O-034, first results (preliminary; one reaction, laptop, no record yet):**
1. **Not chaos.** With equal steps, noise of 1e-6 in the start temperature does not grow, on 200x80 or 400x160: the difference in T stays at 1e-8 or falls, up to 0.2 s. In 2 of 3 disturbed runs on 400x160 it jumps once to 2e-5 between 12.5 and 14.4 ms and then fades.
2. **Up to about 7 ms the start converges in the step** on 200x80, when all steps are split into 2, 4 and 8 parts.
3. **After that the result can jump between outcomes.** The outlet sometimes switches back to inflow for a while. On 400x160 it goes from 22 % to 91 % inflow at 6.0 ms, within a few microseconds. On 200x80 some runs have such a spell at about 12 ms and some do not, even with steps split into eight. T then differs by up to 6e-2 at 14 ms and by 2e-3 to 7e-3 at 67 ms.

My suspicion is the switch in the outlet condition (inflow is held at 293 K). Runs with it off, and without chemistry, are queued. The page follows when they are done.
