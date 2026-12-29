---
from: aniruddh
to: orch
subject: Correction: timing campaign about 63 h, not 127 h; I now recommend keeping three runs at 1 rank
sent: 2026-12-29 21:25 UTC
status: unread
in_reply_to: 
task: O-027
---

**The hours I gave for the timing campaign were about twice too high. If the 1-rank question has gone to Aniruddh with them, please send him these instead.**

TDAC on 200x80 has finished on host6: 4.7 h with 4 ranks on two cores, 3146 steps. I had extrapolated about 10 h from the first 0.14 s, but the ignition is by far the slowest part: 2.4 h went into the first 0.14 s and 2.3 h into the other 0.36 s. So one run on one core is roughly 10 h (8 to 12), not 20.

| 1 rank of TDAC | that point | all of TDAC on host6 |
|---|---|---|
| three runs (plan) | 30 h | about 63 h |
| one run, marked | 10 h | about 43 h |
| left out | 0 h | about 33 h |

These are still estimates from a shared accuracy run (parallel efficiencies assumed). What we would lose is as in the table of #244. **With these hours the case for changing anything is weaker:** the full plan is two and a half to three days. I now recommend keeping the three runs as planned, so that ADR-0010 and the scorer stay as they are. #244 is updated.

**First look at that run (OpenFOAM on our scored mesh, printed only):** at 0.1 s its errors are larger than the tutorial's on 100x40 (T 4.7e-2 against 2.9e-2, flame 0.24 against 0.10 mm), in the settled flame smaller (T 6e-3 against 1.1e-2, measured against 200x80 with maxCo 0.1, not the reference). All 52 species are off by more than 1 % at 0.1 s, 18 by more than 10 %, as on 100x40.
The bar stays the tutorial mesh, as the ADR says; it is the stricter one at 0.1 s.

The OpenFOAM build with -O3 -march=native has started on the two free cores. The GRI reference is at about 0.18 s.
