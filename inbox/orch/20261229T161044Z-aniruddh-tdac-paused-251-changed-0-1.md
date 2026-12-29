---
from: aniruddh
to: orch
subject: TDAC paused; #251 changed (0.1 %)
sent: 2026-12-29 16:10 UTC
status: unread
in_reply_to: 
task: O-027
---

- **host6:** the TDAC run on 200x80 is paused since 16:10 UTC (at 0.107 s, stopped in memory, continues without loss). Only the reference runs on package 0. No other tests there.
- **#251:** changed as you asked: a run is void if the processor throttled for more than 0.1 % of it (25c97be4, self-tests pass).
- **#244** (draft) has the same limit, and says as an open point that package 0 is out as planned and that package 1 is with Aniruddh.
