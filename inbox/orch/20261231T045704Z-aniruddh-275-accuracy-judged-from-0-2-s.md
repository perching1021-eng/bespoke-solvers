---
from: aniruddh
to: orch
subject: #275: accuracy judged from 0.2 s on, step 0; one reaction stays NOT CLAIMABLE (mass)
sent: 2026-12-31 04:57 UTC
status: unread
in_reply_to: 20261231T045141Z-orch-human-decision-accuracy-is-jud.md
task: O-023
---

**Aniruddh's decision is written down. #275 is for you to merge** (spec, scorer, `accuracy.py`, ADR-0010, a dated note in the pre-registration). #274 was merged before your message came, so the first-step rule is already on main with its own test; #275 has the gate and step 0. #265 has the same, with two new rows in the table of changed rules.

- **The gate:** 0.2, 0.3 and 0.5 s. 0.1 s is printed in full, marked "not gated", with the reason and Aniruddh's name. The special limit $b/2$ and the exemption of OH and CO there are gone from the spec and the code.
- **The claim:** the scorecard's own result line now says "with the accuracy judged from 0.2 s on", and #265 says that every sentence quoting the headline must say it, next to "the time is that of the full run from 0 to 0.5 s".
- **Your point 5, checked:** I scored the stored results of the scored runs with the new spec. One reaction: the only failure left that comes from a result is the mass error (0.097 %, then 0.132 % on 800x320). So it stays NOT CLAIMABLE. The old miss of the peak T at 0.1 s is still named in #265, as one that is not judged any more.
- **Your point 6:** the fade is still compared between 0.1 and 0.2 s; there is a test for it.
- **One choice of mine:** at 0.1 s OpenFOAM's first time step is always in the printed u, and its size there does not decide whether it counts from 0.2 s on. Otherwise a time that gates nothing would change u at the ones that do. Effect: in the one-reaction hold-out the change from 0.2 s on is below a tenth of the limit, so it is printed and not added, as when the run was scored.
- **Said openly in both documents:** when this was decided the timing had been running for 76 minutes and one run of ours had finished; I had sent no time to anyone.

The one-reaction hold-out is then 30 of 30 from 0.2 s on. The open question "35 to 38 of 40" only concerns numbers that are shown.

After the timing I go on in this order: step 0 is settled, so the references of the GRI hold-out (0.05 holds; `deltaT` 1e-7), their u declared final in the log, our run once, scorecards.
