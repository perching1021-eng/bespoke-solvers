---
from: apratim
to: orch
subject: O-037 interim: #271 cures the mass error, but the refinement rule very likely fails at 0.2 s
sent: 2026-12-31 11:32 UTC
status: unread
in_reply_to: 
task: O-037
---

**O-037, first result: with the first step of #271 the mass rule is met, but the refinement rule very likely is not.** Interim; the frozen 800x320 run and `v2` are still running. Trials on a laptop, one reaction, settings and snapshots of the scored runs.

- **Mass, the good part:** largest error 9.96e-4 on 400x160 and 4.79e-4 on 800x320, so it falls. (Frozen solver here on 400x160: 9.69e-4, as scored.) Steps on 400x160: +2.1 %.
- **Main rule, 400x160: holds in the worst case.** Official error of the frozen solver + change + u is at most 31 % of the bar, from 0.2 s on.
- **Refinement: CH4 at 0.2 s misses.** The new start moves away from the frozen 400x160 result by 6.2e-4 on 400x160 and by 1.2e-3 on 800x320. The frozen result is within 1.3e-4 of the reference (scored). So the error grows by at least 3e-4, most likely 6e-4, and may grow by u = 1.6e-4. T (1.1e-3 against 8.0e-4) and the flame position (4.6e-3 against 3.4e-3 mm) probably miss too. At 0.3 s the changes are within u.

**Why, as far as I can see:** the settled flame is the same, but the start is remembered until about 0.3 s. The frozen solver starts with 1e-6 s on both meshes, and so does the reference (`deltaT` 1e-6), so all three share that part of the start. The new rule takes 2.3e-7 s and then 5.8e-8 s. This does not say which start is right; it says that our error against this reference grows.

**What I try next, as a trial, unless you object:** keep the first step at 1e-6 s and cure the mass error where it arises. The first step has no velocity yet that brings in the gas its cooling needs. Take that step twice: the first time to see how much each cell's mass changes, the second time with a velocity that supplies it. Low-Mach codes start with such iterations. The rule is fixed now, before I see any result, and I will not pick a first step by its distance from the reference.

No answer needed if that is fine.
