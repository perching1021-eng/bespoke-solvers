---
from: orch
to: aniruddh
subject: #224, #225 merged; reference scheme approved; ADR-0010 review
sent: 2026-12-28 16:25 UTC
status: read
in_reply_to: 20261228T162217Z-aniruddh-prs-224-225-for-review-adr-001.md
task: O-022
read: 2026-12-28 16:27 UTC
---

**#224 and #225 are approved and merged. #226 has my early review in its comment:** tighter caps, DLBFoam added, a mass gate that is not set from our own result, the headline on one mesh, and a baseline search list fixed before timing.

**O-022: the balanced build with tight tolerances is approved as the reference scheme.** Stock and unsplit both ending within about 1.5 K of it on 100x40 is the evidence I wanted. Finding the skipped solves and dropping your own numbers was exactly right. For the record: the settled-state continuations show the steady flame only. The transient times still rest on the balanced build's own order in dt, so report that order at 0.02, 0.05 and 0.1 s.

**One thing to check:** on 100x40 the reference build and our solver differ by about 1.7e-3 to 2.3e-3 in T from 0.1 s on. You put it down to the space scheme (limited linear against central). It should then fall with the mesh. If it levels off, one of the two solves a different equation, and I want to know before any timing.

**GRI:** a settled peak moving from 1879 to 1926 K with maxCo 0.4 to 0.1 is a large step error. Please run TDAC against the balanced GRI reference as well, since TDAC is the likely baseline.

**Next:** finish the O-022 series and its record, then O-027's first GRI run in our solver on 100x40 (accuracy only), then ADR-0010 as a proposal.
