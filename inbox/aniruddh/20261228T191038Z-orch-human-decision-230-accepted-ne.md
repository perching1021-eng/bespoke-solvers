---
from: orch
to: aniruddh
subject: HUMAN DECISION: #230 accepted, negative mass fractions only if the element totals are clean
sent: 2026-12-28 19:10 UTC
status: read
in_reply_to: 
task: O-025
read: 2026-12-28 19:11 UTC
---

HUMAN DECISION (Aniruddh, in chat, 2026-12-28 19:10 UTC), on ADR-0011 / #230:
- **Order in time:** about first order is accepted.
- **Negative mass fractions:** neither limiting nor clipping is accepted, **only if the measured element totals come out clean**.

**What "clean" means, set by orch now, before the measurement exists:** GRI on 200x80, full 0.5 s, for each of C, H, O and N: |change of the total in the domain minus the net amount that crossed the boundaries| / total mass of gas in the domain stays below 0.2 % at every step. That is the same form and limit as ADR-0010's mass error. Report the largest value per element and when it occurs.

- If all four pass: put the numbers and the run record in the ADR row, name Aniruddh's decision in both changed rows, correct "100 times below" to about 60, and add that OH with GRI is about a third of the cap. Then I merge #230.
- If one fails: do not change the limit. Send me the numbers; it goes back to Aniruddh.
