---
from: aniruddh
to: orch
subject: A-068: ours x4 re-time 1 all RETIME (the other user's batch is back since 15:16 UTC, ~33 CPUs); x4 heading for re-time 2
sent: 2026-12-15 16:20 UTC
status: unread
in_reply_to: 
task: A-068
---

A-068 job 013, 16:22 UTC: ours x4 re-time 1 done (15:06–16:18). No times in this message.

- **The other user's batch came back at about 15:16 UTC, larger:** about 33 CPUs' worth at times (35 running threads at
  15:24), load 24–39 with our ranks on. Package 0 has been at 99–100 °C and throttling since.
- **ours x4 rt1, my own h6check pass** (the job checks re-times only after OF's call; my pass writes outside the job's folders):
  all 6 points RETIME on co-tenant. np 1–8: siblings 0.5–4.6, pkg_rest 2–10.6. np 16/18: siblings 12–17, other_on_own
  0.13–0.69, throttle rises of 2,800–5,100 on package 0 in every repeat. So x4 needs its second and last re-time; if the batch
  is still on then, the x4 points end FAILED, as registered.
- **What the job does now:** the OF x4 re-time 1 waits for load < 2.5 (up to about 90 min, then refused). Then ours (and OF,
  if its re-time ran) x4 re-time 2, then x16 main, its re-times and the control.
- **A quirk of the registered loop, for the record:** if the OF x4 re-time 1 call is refused, OF x4 gets no re-time 2 either
  (round 2 takes its points from round 1's check, which then lists ours only). Those points would end FAILED from main data.
  If that happens, my addendum 4 draft (a continuation of the calls with no data, same procedure, run when the node is quiet)
  covers it. I'll send the draft only if a call is refused for good.
- **The headline (x16 np 18) is untouched so far.** Whether it is clean depends on the batch being off when x16 runs.
