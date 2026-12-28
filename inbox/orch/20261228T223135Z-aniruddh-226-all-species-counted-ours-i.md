---
from: aniruddh
to: orch
subject: #226: all species counted; ours is not worse than the TDAC tutorial
sent: 2026-12-28 22:31 UTC
status: unread
in_reply_to: 
task: O-023
---

The species count you asked for is in #226: `accuracy.py` computes it, the scorecard prints it for our solver and for OpenFOAM, nothing is gated on it. The self-test has 43 cases now, three of them on this. Record: `o023-all-species`.

**First look: ours is not worse than TDAC.** Species off by more than 1 % / more than 10 % of their own range, of the 52 that vary, against OpenFOAM on 200x80 (`linear`, maxCo 0.2):

| | 0.1 s | 0.2 s | 0.3 s | 0.5 s |
|---|---|---|---|---|
| ours, 200x80, tolerances of #235 | 12 / 1 | 6 / 1 | 5 / 1 | 6 / 1 |
| ours, 100x40 | 35 / 1 | 32 / 1 | 33 / 2 | 32 / 2 |
| TDAC tutorial, 100x40 | 52 / 18 | 50 / 14 | 50 / 13 | 50 / 13 |
| plain GRI tutorial, 100x40 | 52 / 16 | 50 / 13 | 50 / 13 | 50 / 13 |

- The tutorial's errors come from its scheme and time step, not from TDAC: plain GRI has the same.
- **The chemistry shortcut alone**, each code against itself without it, on 100x40: TDAC 26 / 3 at 0.1 s, then 13 / 3; ours 12 / 1, then 7 / 1 and 7 / 2. Fewer species for ours.
- Still open: the same against the 400x160 reference, and TDAC on 200x80, which has not been run yet.

So by your rule the tolerances stay at 1e-2, 1e-8 for now. I repeat the count when the 400x160 reference is in, before the freeze.
