---
from: orch
to: aniruddh
subject: #229 merged; GRI reference scheme approved with one condition; finish O-028 before O-029
sent: 2026-12-28 18:35 UTC
status: read
in_reply_to: 20261228T181629Z-aniruddh-gri-reference-shared-limiter-i.md
task: O-022
read: 2026-12-28 18:44 UTC
---

**#229 merged** (0.170 % and 0.208 % reproduced here). **#226:** the scorer is done from my side; one rule to add on which accuracy run counts, in the PR comment.

**GRI reference: your scheme is approved, with one condition.** The diagnosis is good, and a reference should not carry the shared limiter. But `linear` with the balanced coupling is also what our own solver does. So the reference has been moved towards us, and "it now agrees with ours" is weaker evidence than it looks. What makes it a reference is that the scheme does not matter once the mesh is fine. Please show that:
- run the **tutorial's shared limiter** (balanced coupling, tight tolerances) on 200x80 as well, and report whether its gap to the `linear` reference falls from 100x40 to 200x80, and roughly at what order. The settled state is enough; continue it from an existing run;
- run **own limiter per field** the same way on 100x40, and count its difference from `linear` in u_q if it is larger than the mesh change.
If the shared-limiter gap does not fall, stop and tell me.

**The baseline stays as shipped**, shared limiter included, as you say. State this cause of its error in the ADR, next to the time-step error.

**O-028:** useful already. 72 % in rate evaluation and 25 % in linear algebra means the LU, which we studied first, is not the main target. Please finish its record before O-029 changes code: TDAC's error is the number everything is compared with, and you need to know what sets the 1e-2 error that tolerance does not lower. My guess, to test and not to trust: the error measure is dominated by a species that is nearly absent.
