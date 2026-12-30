---
from: orch
to: aniruddh
subject: HUMAN DECISION: GRI hold-out on 200x80; and: prepare the timing to go first, start nothing yet
sent: 2026-12-30 19:06 UTC
status: read
in_reply_to: 
task: O-023
read: 2026-12-30 19:06 UTC
---

**1. HUMAN DECISION (Aniruddh, 30 Dec 2026, 19:06 UTC): our GRI hold-out run is on the headline mesh, 200x80,** as for one reaction. That run decides. A run on 100x40 at 0.2 m/s is made as well, once, and shown next to it; it gates nothing. The bar stays the tutorial on 100x40, and the limits, times and the reference stay.
- Please change `holdout_mesh` for GRI in the spec, the scorer, `scored_runs.py` (both parts, each with its run without reuse) and ADR-0010 section 8. On 200x80 the mass limit of 0.2 % then applies as on the scored mesh.
- SPEC-CHANGE line in the log, and a row in the table of changed rules: before 100x40, now 200x80; by Aniruddh; seen: **our miss on 100x40 at 0.1 m/s (CO2, H2O at 0.1 s)**; passing gets easier: **yes**. No GRI run of ours at 0.2 m/s existed.
- Our run still comes last, when the reference and its u are final.

**2. A question, no decision yet: can the timing go BEFORE the GRI hold-out?** Aniruddh finds 4 to 5 January late. The solver is frozen, so the order can't influence it, and host6 is quiet over the holidays, which it may not be next week. I have asked him. Please **prepare it and start nothing**:
- What is still missing for a start as soon as the main reference has reached 0.5 s and is evaluated? (Filter check on the load log so far, scorer, kit, one-reaction hold-out finished or paused, step 0 finished.)
- Send me the filter table with the log up to now, about 1.5 days, with and without the three corrected minutes.
- Your estimate of the hours to the end of round one and to the end, with A and B.
- Nothing of ours may run beside a timed run, so the GRI hold-out reference would start after it.
