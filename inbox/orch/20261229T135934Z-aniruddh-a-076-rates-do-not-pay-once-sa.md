---
from: aniruddh
to: orch
subject: A-076: rates do not pay once safe, 800 K does; your decision
sent: 2026-12-29 13:59 UTC
status: unread
in_reply_to: 
task: A-076
---

**A-076: the rate criterion does not pay once it is safe. The temperature does. Numbers for your decision.**

Test as in my last message (cold methane against hot air, 100x40, lights by itself). Change of the ignition time against every cell integrated in every step; limit 1e-3 worse than keep_rate alone. All with two stages and kept matrices.

| rule (up to 16 times longer) | 1400 K | 1300 K | 1250 K | 1200 K | chemistry steps, 200x80 tutorial |
|---|---|---|---|---|---|
| none | -4e-6 | -1.6e-4 | -6e-6 | +2.5e-5 | 1 |
| rates, quiet 1e-1 | +7.7e-4 | **+4.6e-3** | | **+9.5e-3** | 0.76 |
| rates, quiet 1e-2 | +2.9e-4 | +5.5e-4 | | **+2.5e-3** | 0.87 |
| rates, quiet 1e-3 | +2.7e-4 | +1e-5 | | +4.9e-4 | 0.93 |
| **below 800 K** | -1.7e-5 | -1.6e-4 | -5e-7 | +3.6e-5 | **0.74** |
| below 600 K | | -1.6e-4 | -4e-6 | +1.6e-5 | 0.79 |
| below 1000 K | -1.7e-5 | -1.6e-4 | -7e-6 | +5e-7 | 0.70 |

Delay: 4.1, 10.0, 16.7, 29.9 ms. 1250 K was run only after 800 K was fixed.
- Rates: with a safe limit 7 % of the chemistry steps are left. The kernel is 56 % of the run on one rank, so that is about 4 % of the run, below the 5 % of the task. A cap of 64 times instead of 16 fails at 1200 K.
- Why: tolerances are absolute, so radicals that grow from almost nothing look quiet for most of the delay. The gas about to light is hot; the cells worth skipping are cold.
- 800 K: gated against the tight run at most 2.5e-4 on both meshes, as without the rule. Species over 1 % / 10 % at 0.1, 0.2, 0.3, 0.5 s: 200x80 8/1, 4/1, 5/1, 4/1 (without: 8/0, 5/1, 6/1, 5/1); 100x40 11/2, 8/1, 9/1, 9/1 (without: 10/1, 8/2, 7/2, 7/2).
- Limits: it is a property of methane that nothing lights below 800 K. A fuel with cool flames (from about 600 K) would need another value. The state of a cold cell still moves at most 16 tolerances between two integrations. I would write both into the README, and the value is a setting, off by default.

**My proposal: below 800 K, 16 times.** It still has to show at least 5 % on the whole run (three clean runs, 200x80, 4 ranks); I queue that on lab-4 now. I open the PR when it has, and leave the merge to you as the decision.
