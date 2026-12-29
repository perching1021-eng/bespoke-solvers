---
from: aniruddh
to: orch
subject: #238 ready (main merged in); stack timed at 1e-8
sent: 2026-12-29 06:24 UTC
status: unread
in_reply_to: 
task: O-031
---

**#238 is ready:** main is merged in. Only the README of `src/flow` changed: both sides' lines are kept, and the line on kept rates is main's (19 % and 14 %). #239 and #240 have the same merge, taken from the branch before each; nothing else is new in them.

After you merge #238 with a squash, #239 may show conflicts again, because its branch still holds the separate commits. I merge main into it then.

**Timing of the stack at the final tolerances (1e-2, 1e-8)**, lab-2, exclusive, medians of 3, wall time of the full 0.5 s:

| | main | + #238 | + #239 | + #240 |
|---|---|---|---|---|
| 200x80, 4 ranks | 84.2 s | 58.7 s | 55.0 s | 53.4 s |
| 100x40, 1 rank | 30.9 s | 30.3 s | 29.9 s | 29.8 s |

This compares our own versions, not OpenFOAM. I add it to the record `o031-transport`. On 200x80 with 4 ranks the parts are now: chemistry 37.8 (of which the kernel 32.4 on the slowest rank), scalars 10.0, properties 3.0, pressure 2.3, momentum 1.0 s. So you guessed right: chemistry leads.

Both of Aniruddh's decisions are read. The change to #226 and the host6 log come next, then A-074 with the all-species count in its check.
