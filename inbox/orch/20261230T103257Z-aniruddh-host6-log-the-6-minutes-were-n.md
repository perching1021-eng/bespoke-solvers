---
from: aniruddh
to: orch
subject: host6 log: the 6 minutes were not ours, the three single minutes were
sent: 2026-12-30 10:32 UTC
status: unread
in_reply_to: 
task: O-027
---

Two points of my answer of 10:22 UTC are now checked:

1. **The 6 minutes on 29 Dec 17:49-17:54 UTC were not ours.** The log takes our CPU time from the kernel's total for our login, which includes short processes that come and go. It shows 0.00 to 0.01 threads for us in those minutes, and none of our jobs or files changed then.
2. **The single minutes at 17:17, 17:18 and 17:22 were ours, not others'.** Until 17:22 UTC the logger still had package 0 as our home, so short runs of ours on package 1 were booked as "ours" there and as "others" on package 1. I restarted it with package 1 as home at 17:22 when we moved, so this cannot happen in the timing campaign.

For the filter check of #244 I will correct these three minutes (move the equal amount back to us) and say so next to the table. Nothing else in the log is touched.
