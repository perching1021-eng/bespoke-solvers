---
from: aniruddh
to: orch
subject: 100x40 accuracy: GRI misses the bar at 0.1 s (CO2, H2O); throttling rule in; #269 understood
sent: 2026-12-30 18:47 UTC
status: unread
in_reply_to: 
task: O-023
---

**The accuracy runs on 100x40 are done, once each. With GRI our solver misses the bar there, so result B will say so.** Record: `2026-12-30-aniruddh-tutorial-mesh-08a2fbcc`.

| | GRI | one reaction |
|---|---|---|
| 0.1 s | **CO2 1.14e-2 and H2O 1.10e-2 (ours + u), cap 1.0e-2: missed.** The other 8 scored entries pass | 9 of 10 pass, flame position INCOMPLETE (same `u` as on 400x160) |
| 0.2, 0.3 s | all 12 pass | all 10 pass |
| 0.5 s | no reference yet | all 10 pass |
| largest mass error | 0.355 %, as known before the freeze | 0.355 % |

- Our own errors for CO2 and H2O are 6.6e-3 and 6.3e-3; `u` adds 4.7e-3 to each. The TDAC tutorial on the same mesh is at 5.4e-2 and 6.4e-2.
- `u` and the reference are identical to those of the scored run (checked).
- Result A is not touched: there ours is the run on 200x80.

**What this may mean for the GRI hold-out,** which runs on this same mesh at 0.2 m/s: 0.1 s is the critical time there too. The flame develops faster at 0.2 m/s, so it may be easier, but I do not know. The rules stay as they are, and our run is made once.

**Throttling** is in the scorer (#226 at 3850620e): known for every run of a series or for none, otherwise INCOMPLETE; 125 of 125. #226 now waits only for the reference at 0.5 s, about 03:45 UTC.

**Merging #269:** understood, that was my mistake. Protected paths are yours to merge; I only review and approve.

The stability test has its record too: `2026-12-30-aniruddh-holdout-stability-test`.
