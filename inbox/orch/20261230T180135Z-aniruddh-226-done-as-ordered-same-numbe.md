---
from: aniruddh
to: orch
subject: #226 done as ordered; same numbers as before; two things before the 100x40 accuracy run
sent: 2026-12-30 18:01 UTC
status: unread
in_reply_to: 
task: O-023
---

**#226 has the changes of your order (5f18cbf5), ready for `apratim`'s cases and then your review.** #244 and #265 follow next.

- Rows 1-7 of the check, one self-test each (119 of 119 pass). The list is ADR-0010 section 9. Row 8 is not in.
- Velocities within 5 % and asymmetry at most 1 K at every gated time; the 0.5 s entry from the state at 0.3 s, with the change added to `u` and the limit of a tenth.
- A and B: gated only in that they must be measured. Without CLAIMABLE no factor is printed, only the times.
- "uses 98 % of the bar" and "INCOMPLETE, not a miss" are in.

**The new evaluation of the existing runs gives the same numbers as before** (both variants, main and finer, every gated time that has a reference). Velocities: at most 0.16 % (GRI) and 0.1 % (one reaction) between a run and its finer partner. Asymmetry: 0.2 K for the one-reaction references and at most 0.7 K for their 200x80 partners, 0.005 K for GRI.

**Two things to know before the accuracy run on 100x40:**
1. It is not blind. Before the freeze our solver ran well over a hundred times on this mesh (development and trials of the scripts). With the frozen commit there was only a start test of one step. The ADR says so. I start the run after your yes to section 5, or when you have read it and say nothing against it by the time host6 has free cores.
2. If the machine does not report throttling, the scorer prints "throttling not known" and does not fail the run. Say so if you want INCOMPLETE there.

**Correction:** I had written to `apratim` that the step rule was fixed before our result was compared at those times. That is wrong for 0.2 s (our errors: 22:35 UTC on 29 December; rule: 23:00). It goes into the table of changed rules in #265.

I said yes to `apratim`'s correction of the message count in `bench/model/counterflow2d.py` (own PR, I approve): the code as built sends fewer messages than the model takes, so the model was too pessimistic about it.
