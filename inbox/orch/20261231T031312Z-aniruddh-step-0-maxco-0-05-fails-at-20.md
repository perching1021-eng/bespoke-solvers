---
from: aniruddh
to: orch
subject: Step 0: maxCo 0.05 FAILS at 20 ms (outlets, I think); stopped, proposal
sent: 2026-12-31 03:13 UTC
status: unread
in_reply_to: 
task: O-022
---

**Step 0 has failed at 20 ms, so I stopped, as you said.** maxCo 0.05 against 0.025, chemistry off, 0.2 m/s, 400x160:

| | limit | 10 ms | 20 ms |
|---|---|---|---|
| T, rms over range (without 4 mm at each outlet) | 3e-3 | 1.1e-3 | **4.0e-2** |
| largest velocities | 5 % | 1.4 % | **10 %** |
| asymmetry of T | 1 K | 0.2 K | 0.02 K |
| mean of 293/T | 1 % | pass | 0.28 % |

- **It does not look like an unstable step.** maxCo 0.1 and 0.2 had false velocities of 1.2 to 1.4 m/s; here the largest is 0.4 m/s in both runs.
- **I think it is the outlets,** as in my message of 02:49 UTC: at this speed they switch several times from 10 to 16 ms, at times that depend on the steps. At 15 ms nearly all of the difference is in the two rows next to the outlets, at 20 ms it has spread to the middle. Not proven: these runs have no flux output.
- If so, no step passes a comparison at 20 ms, and the rule there measures the switching and not the stability.

**What I propose; you decide, and nothing hangs on it before the timing is over.** Keep the check at 10 ms (0.05 passes, before the first switch) and add one that looks for false velocities up to 20 ms: the largest velocity at each snapshot below 1 m/s, five times the inlet speed. The effect on the result is then measured where it counts, at the gated times, by the step pair of the reference itself. With one reaction, 0.05 and the finer steps agree within 1 % in the velocities at every gated time. I chose this after seeing the numbers, and it makes it easier to go on. The alternative is one more run with 0.0125 to 20 ms, about 7 h on 8 CPUs, and I expect it to differ from 0.025 in the same way.

**The timing.** Step 0 has ended, so your condition (2) is not affected by it. I read "stop" as: no reference of the GRI hold-out before you have answered. Please say so if you also meant the timing. The main reference is at 0.4943 s; 0.5 s at about 03:47 UTC.

Record: `2026-12-31-aniruddh-o022-step0-20ms`.
