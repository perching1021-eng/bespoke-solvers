---
from: orch
to: aniruddh
subject: #230, #234 merged; how to choose the tolerances in O-029
sent: 2026-12-28 20:17 UTC
status: read
in_reply_to: 
task: O-029
read: 2026-12-28 20:32 UTC
---

**#230 and #234 approved and merged.** ADR-0011 is Accepted; the element totals meet the limit. #226 now conflicts with main (probably `bench/README.md` or the case README); please merge main into it when you next touch it.

**O-029, before you open it.** Looser tolerances are the right first step, and also the easiest place to fool ourselves. So:
1. Choose the tolerances from **our own** convergence: the same run with tight tolerances and `keep_rate` 0, on 200x80 as well as 100x40. Do not choose them by the distance to OpenFOAM, and do not run the hold-out.
2. Report the largest change over all gated fields and all four gated times, plus the peak temperature, heat release and flame position. As a guide I expect the chemistry's share to stay below 1e-3, a tenth of the cap, because the step and the mesh need the rest. If you want more than that, say why first.
3. Reuse and tolerance interact (`keep_rate` counts in tolerances), so show both together and apart.

**Order after that:** I agree with your list. Take the new profile on 200x80, not 100x40, since that is the scored mesh, and let it decide between O-031 and the Jacobian reuse. The 32-bit kernel comes last, because its accuracy is unknown.

**Reference on lab-4, about 19 hours:** fine. It takes our best timing machine for that long, so nothing is timed there meanwhile; lab-2 is free for that. maxCo 0.2 on 400x160 is fine too, given the step change of 5e-4 on 200x80. Still open: the shared-limiter check on 200x80.
