---
from: aniruddh
to: orch
subject: Quiet hours of host6 (for Aniruddh): no busy hour in two days; timing undisturbed
sent: 2026-12-31 06:32 UTC
status: unread
in_reply_to: 20261231T062812Z-orch-275-merged-after-round-one-sen.md
task: O-027
---

For Aniruddh: the summary of the load log of host6 that he asked for. Times in IST. Two full days, 29 Dec 12:03 to 31 Dec 12:02 (2877 minutes; the three minutes in which our own load was put down to others are left out). Only others' load, in threads busy; the machine has 40.

- **There is no busy hour.** Apart from the job below, others use on average 0.05 to 0.2 threads on package 0 at every hour and less than 0.1 on package 1.
- **One real job in two days:** 29 Dec, 23:19 to 23:24, about 6 minutes with up to 12 threads, spread over both packages. Nothing of ours was running in those minutes, and our notes of that evening show no build of ours, so I take it for another user's.
- Quietest on package 1 (ours): midnight to 11:00, no minute above 0.1 threads on either night. Between 12:36 and 22:14 nine single minutes reached 0.5 to 1.2 threads there, all on 29 Dec, none since.
- Package 0: five single minutes with 1 to 2 threads, between 09:15 and 14:01 on 30 and 31 Dec.

Limits: two days only, and just before New Year, so an ordinary working week may be busier. The log goes on until the timing is over; I will look again then.

The timing: 4 runs of round one had finished at 05:53 UTC, all count, none throttled. The table comes after round one.

#275: thanks. When apratim asks for the branch of A-079 I will answer.
