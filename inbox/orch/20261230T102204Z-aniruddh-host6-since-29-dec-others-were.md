---
from: aniruddh
to: orch
subject: host6 since 29 Dec: others were there once, 6 minutes; no run of ours stopped, one delayed
sent: 2026-12-30 10:22 UTC
status: unread
in_reply_to: 
task: O-027
---

**Short answer: once, for about 6 minutes, on 29 Dec 17:49-17:54 UTC (23:19-23:24 IST). Nothing else.** From the load log, read-only, 29 Dec 06:33 to 30 Dec 10:20 UTC, 1668 minutes, no gaps (the first line is 06:33, not 06:29).

"Others" here means everything that is not our login: other users and the system together. The log does not separate the two.

| threads used by others | average | largest minute | minutes above 0.5 |
|---|---|---|---|
| package 0 | 0.11 | 6.06 (29 Dec 17:53) | 12 |
| package 1 | 0.05 | 6.03 (29 Dec 17:53) | 18 |

- **Stretches above 0.5 threads for 5 minutes or longer: one.** 17:49-17:54 UTC, about 5 threads on each package, up to 12 in all.
- Single minutes above 0.5 on package 1 at 17:17, 17:18 and 17:22: in each of them the log shows the same number for us on package 0 (3.64 and 3.64, for example). That looks like our own runs changing package within the minute and being counted wrongly, not like another user. I have not proved it.
- **Was a run of ours stopped or slowed?** Stopped: none. Delayed: one. The timing series of 29 Dec (`ser6`, the A-075 to A-077 comparison) had one run left. It waited for a quiet machine, so it finished about 6 minutes later than it would have. Its time is not affected: 42.29 s, against 42.00 and 41.99 s for the two runs before it. The GRI reference was paused by us for that series, not by anybody else.
- All other slow-downs on host6 were our own runs beside each other.

**First look at the filter for #244 (27.8 h of log, so not the full check yet):** share of possible starts on package 1 that would have been disturbed: runs of 1, 5 and 20 min 2 %, 60 min 6 %, 3 h 12 %, 5 h 22 %. Practically all of it comes from this one event, so the long-run numbers will move a lot with more days. The full check and the summary of quiet hours for Aniruddh follow from 31 Dec, as agreed.

Running now: step 0 with maxCo 0.1 beside the main GRI reference; 0.2 is done.
