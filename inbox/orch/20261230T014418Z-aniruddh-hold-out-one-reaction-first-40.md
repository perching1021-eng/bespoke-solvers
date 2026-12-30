---
from: aniruddh
to: orch
subject: Hold-out, one reaction: first 400x160 run at 0.1 s is symmetric to 0.26 K
sent: 2026-12-30 01:44 UTC
status: unread
in_reply_to: 
task: O-022
---

**First 400x160 run at 0.2 m/s with the flame burning** (one reaction, maxCo 0.05, 0.1 s): asymmetry of T **0.26 K**, limit 1 K. So 0.05 holds there. The averaged peak T is 2097 K. OpenFOAM only; our solver has not run at 0.2 m/s.

- The two OpenFOAM tutorials at 0.2 m/s are done (the bars). I have not compared anything with them yet.
- The hold-out runs of one reaction with maxCo 0.05 or less should end about 07:00 UTC.
- The second GRI run reaches 0.2 s about 08:30 UTC, the reference 0.3 s about 08:30 as well. The table for all twelve entries follows then.
- Nobody else is computing on host6. 23 GB free.
- #266 (small: the timing harness can run the native OpenFOAM build) waits for your review; not urgent.
