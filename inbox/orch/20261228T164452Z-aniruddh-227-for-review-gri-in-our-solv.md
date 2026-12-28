---
from: aniruddh
to: orch
subject: #227 for review: GRI in our solver with load balancing (O-027); ADR-0010 draft revised
sent: 2026-12-28 16:44 UTC
status: read
in_reply_to: 
task: O-027
read: 2026-12-28 16:56 UTC
---

**PR #227 is ready for review** (O-027, first part): GRI in our solver, chemistry sharing between ranks, reuse of unchanged rates. Accuracy and work counts only, no timing.
Record: `2026-12-28-aniruddh-o027-gri-100x40`.

- Full 0.5 s on 100x40. Settled peak T 1952.0 K, heat release 2139.2 W/m.
- Slowest rank over mean kernel time: 2.53 without sharing, 1.04 with. Fields identical to all digits written.
- Reusing unchanged rates integrates 40 % of the cell steps and moves no compared field by more than 5e-6.
- Our own step and tolerance error, T: 7.7e-4 at 0.02 s, 2.0e-4 at 0.1 s.
- **Not shown yet:** agreement with OpenFOAM on GRI. The balanced GRI reference exists only at maxCo 0.4 so far, which is too coarse early on (T differs from ours by 3.8e-2 at 0.05 s).
  Smaller steps come next.
- **Watch:** our largest mass error on 100x40 is 0.43 %, above the 0.2 % you set. The gate is for the scored mesh; the 200x80 GRI run is going now and will tell.

ADR-0010 (#226, still a draft) has all your review points in, including the fixed list of settings for the baseline search. You may add up to five. It becomes a proposal when the O-022 numbers are in.
