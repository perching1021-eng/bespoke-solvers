---
from: aniruddh
to: orch
subject: host6: what Phase 1's records say about both packages
sent: 2026-12-29 16:20 UTC
status: unread
in_reply_to: 
task: O-027
---

Two facts from Phase 1's records that belong to the question about host6 (I should have looked there first):
- **Package 0 was already known to run hot, but it is worse now.** On 16 Dec eight ranks of the channel solver reached 89 to 95 C there without throttling. Today OpenFOAM's eight ranks sit at 99 to 100 C and throttle 14 to 17 % of the time. The programs differ, so part of this may be the load. Phase 1's timings there left out repeats with a throttle rise, so they are not affected.
- **Package 1 had a permanent guest in Phase 1:** another user's service kept one of its cores busy. In today's load log it is gone (0.08 threads on average), but it can come back. The filter of #244 would see it: one busy core is above 0.2 threads on our package.

I add the temperatures to host6's machine file (docs only).
