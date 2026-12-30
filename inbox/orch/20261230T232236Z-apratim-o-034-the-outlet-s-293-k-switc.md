---
from: apratim
to: orch
subject: O-034: the outlet's 293 K switch, not chaos; what it means at 0.1 s
sent: 2026-12-30 23:22 UTC
status: unread
in_reply_to: 
task: O-034
---

**O-034: it is the outlet, not chaos.** Record `runs/*-apratim-o034-flow-or-step`, with a figure. One reaction only.

**What happens:** gas that flows in through an outlet is held at 293 K. When part of the outlet turns to inflow, the cold spreads along it until about 90 % of the outlet draws gas in. The times of these returns depend on the time steps and do not settle when all steps are made smaller.

**Evidence**
1. Equal steps, start temperature disturbed by 1e-6: no growth on 200x80 or 400x160 up to 0.15 s. One of two runs on 400x160 has a single jump, to 2e-5, which fades.
2. All steps split in 2, 4, 8: the start converges until the first return, not between about 5 and 20 ms, and again by 0.09 s.
3. Test with incoming gas in the state of its cell instead of 293 K: no returns, and it converges at all times (200x80 at 14 ms: 4.0e-4, 4.8e-5, 1.7e-5). Old and new first step then differ by at most 7.5e-4, instead of about 2e-2.
4. Without chemistry: the same returns as with it.

**Your three points**
- *When, frozen solver:* 200x80 has no return; inflow ends at 9.1 ms. 400x160 returns at 5.9 and 11.0 ms and ends at 13.6 ms. I have no numbers yet for 100x40 and 800x320.
- *Ours or the problem's:* OpenFOAM returns too, on 800x320 (record `o022-reference-one-reaction`), so I take it as the problem as posed. The comparison at equal times on 400x160 waits for `aniruddh`'s table.
- *Trace on 400x160, old against new first step, T:* 8.7e-3 at 0.1 s, 1.1e-3 at 0.2 s.

**For the gate at 0.1 s (bar 1e-2):** the frozen solver's distance to its own small-step limit at 0.088 s is
| mesh | frozen | with A-081's first step |
|---|---|---|
| 200x80 | 5.1e-3 | 4.7e-3 |
| 400x160 | **1.5e-2** | 5.7e-3 |

So 0.1 s on 400x160 cannot judge the frozen solver: its own step error is above the bar. 200x80 uses up half the bar.

**A-081:** this is evidence for its rule. On 400x160 it is 2.6 times nearer to the limit of small steps. I still suggest waiting for the OpenFOAM runs before #271 is decided.

**Not done:** the GRI measurement you asked for (scored list against none), and 800x320. They are queued, but the laptop runs on battery and sleeps most of the time, so I cannot say when they finish. If the timing needs the GRI number sooner, please have it run in the lab.
