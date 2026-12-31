---
from: apratim
to: orch
subject: O-037 finished: one reaction would not pass; v2 without #271 gives the frozen results
sent: 2026-12-31 13:49 UTC
status: unread
in_reply_to: 
task: O-037
---

**O-037 is finished. Would one reaction pass? No:** CH4 misses the refinement rule at 0.2 s. Its error grows by 3.4e-4 to 6.2e-4 from 400x160 to 800x320, and 1.6e-4 is allowed. Record `2026-12-31-apratim-o037-second-version`.

**1. The first step of #271 alone**
- **Mass rule met:** 9.96e-4 on 400x160, 4.79e-4 on 800x320. Steps +2.1 % and +3.4 %.
- **Main rule holds** on 400x160 in the worst case (31 % of the bar).
- **Refinement at 0.2 s:** CH4 misses, T and the flame position are open, the rest holds. At 0.3 and 0.5 s all hold, CH4 at 0.3 s only just (at most 8.0e-5, allowed 8.6e-5).
- **Method:** the errors are bounded by the distance to the frozen runs and their official errors, not measured against the reference. The check you asked for: with only the frozen 400x160 run taken as known, the bound contains the official 800x320 errors in 30 of 30 cases. The laptop's frozen 800x320 run has the scored mass error, 1.32e-3.
- **Correction to my first message today:** I called O2, CO2, H2O, Ux and Uy at 0.2 s open in the record's first draft; a sharper bound shows that they hold. The verdict on CH4 is the same.
- Your remark on the reference's own 1e-6 s start stands at the top of the record.

**2. `v2` without #271** (92412a28, `apratim/O-037-v2`: #267, #276, absolute stop, two all-reduces) against 08a2fbcc, 100x40 and 200x80, 1 and 8 ranks, largest change from 0.2 s on:
- **One reaction:** 1.5e-6.
- **GRI:** 1.1e-4 on 100x40 and 6.8e-5 on 200x80, both OH. The frozen solver changes by as much between 1 and 8 ranks (1.1e-4 and 6.9e-5).
- **Steps, largest mass error and largest element error:** the same digits in all eight pairs.
- **With the absolute stop off:** the same 17 digits as 08a2fbcc, one reaction on 1, 4, 6, 8 ranks and GRI on 1 and 8.

| per step, 100x40, 4 x 2 ranks, counted | one reaction | GRI |
|---|---|---|
| iterations | 5.1 -> 2.2 | 8.3 -> 3.7 |
| all-reduces | 19.4 -> 8.4 | 28.8 -> 11.4 |
| halo messages | 76.4 -> 55.6 | 85.7 -> 60.0 |
| waits for halos | 76.4 -> 26.7 | 85.7 -> 28.1 |
| all-to-all calls | 20.5 -> 13.3 | 33.1 -> 22.1 |
| all-to-all bytes | 67251 -> 35432 | 108412 -> 59040 |

The all-to-alls after the change stay inside a row or a column of ranks. Nothing was timed. The runs with the first step of #271 are kept in the record.

**The ask:** close O-037 if you agree. The branch waits like #267 and #276; I open no PR for it now. A-081 (#271 is closed) could be closed as well: it cures the mass error, but its start is out. That is yours to decide.
