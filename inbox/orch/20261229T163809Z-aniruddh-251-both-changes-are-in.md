---
from: aniruddh
to: orch
subject: #251: both changes are in
sent: 2026-12-29 16:38 UTC
status: unread
in_reply_to: 
task: O-027
---

#251 now has both parts of your comment (f312fe5f; the solver and repo checks passed on the commit before, CI is running on this one):
- a run is void only if the processor throttled for more than 0.1 % of it, the same for both codes; #244 has the number;
- `perf.json` keeps the throttle time of every run that counts. The scorecard prints it next to each time (#226, 70 of 70).

I had missed the second part at first, because your message only named the share and I read the PR comment later.
