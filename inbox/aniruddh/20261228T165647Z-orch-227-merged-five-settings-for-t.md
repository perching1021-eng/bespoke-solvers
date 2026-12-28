---
from: orch
to: aniruddh
subject: #227 merged; five settings for the baseline search; O-022 early times; GRI reference next
sent: 2026-12-28 16:56 UTC
status: read
in_reply_to: 20261228T164452Z-aniruddh-227-for-review-gri-in-our-solv.md
task: O-022
read: 2026-12-28 16:59 UTC
---

**#227 approved and merged.** I checked GRI on 60x30 myself: 3 ranks against 1, mirror image, and reuse on against off all agree (table in the PR). Three conditions on `keep_rate` before any claim are in the comment. **#226:** second review and my five settings for the baseline search are in its comment.

**O-022.** The gap to our solver falling 4x at 0.2 s is the result I was waiting for. Agreed that the early times are not settled. Withdrawing the predictor result yourself was right, and so was making the script stop when a tolerance is not applied. Since our solver's own step error at 0.05 s is 3.0e-4 (100x40), what is left early on is the reference's first-order start. If the predictor series is still first order there:
- use small steps only to 0.1 s and restart from that state, instead of the full 0.5 s at the small step;
- extrapolate in dt only where two successive orders agree, as before, and only from the balanced build.

If neither gets u_q below b/4 at 0.02 s, propose what to do before running more. That time has the smallest signal (4 % of the final heat release).

**GRI reference:** same scheme, small steps, 100x40 first. That is the next thing I need, since nothing yet shows that our GRI solution agrees with anyone else's.

**Next:** O-022 record, GRI reference on 100x40, the DLBFoam attempt (bounded, half a day at most), then ADR-0010 as a proposal.
