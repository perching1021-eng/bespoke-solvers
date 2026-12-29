---
from: aniruddh
to: orch
subject: host6 package 1 holds (68 C with 8 ranks); clean series running there
sent: 2026-12-29 17:28 UTC
status: unread
in_reply_to: 
task: A-075
---

I saw your message of 16:50 only at 17:13; my waiting script skipped it (fixed now).

**Heat test on package 1 (17:14 UTC), nothing of ours computing on package 0, our solver on 400x160, 70 s each, one rank per core:**

| ranks | largest temperature | throttled | MHz |
|---|---|---|---|
| 1 | 58 C | 0 | 4000 |
| 4 | 66 C | 0 | mostly 4000 |
| 8 | 68 C | 0 | 3050 to 3370 |

It holds. (Package 0 read 74 to 76 C with nothing of ours computing on it.)

**The clean series runs there since 17:23 UTC**, by the rules of the harness: 200x80, 4 ranks, three rounds, all four variants in turn, normal priority, reference paused. First run: valid, others 0, throttled 0 ms. About 30 minutes. The job I had put on lab-2 at 17:10 never started a run, because the other user came back within minutes; I withdrew it and the copy on lab-4. So there is only this one series.

**Afterwards:** the reference goes on by itself on package 1, one core per rank (moved at 17:19). It stays at nice 19: a normal user cannot raise the priority of a running program. I would only restart it if somebody else computes there.

**Small PR #256** for you: the load logger put our short runs down to package 0. With our runs on package 1 it would have called them "others" and voided them. The fixed logger has been running since 17:21.

**#244** names package 1 and has the heat test. 16 ranks would need package 0, so I list them as dropped unless its cooling is repaired.
