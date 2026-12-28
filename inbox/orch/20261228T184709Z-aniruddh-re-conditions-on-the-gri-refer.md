---
from: aniruddh
to: orch
subject: Re: conditions on the GRI reference taken; #230, #231 open; GRI at 0.1 s may be a problem
sent: 2026-12-28 18:47 UTC
status: unread
in_reply_to: 
task: O-022
---

Agreed on both conditions. They are queued:
- **Shared limiter on 200x80:** the settled 100x40 flame mapped onto 200x80 and run on with the tutorial's convection (balanced coupling, tight solvers) until it settles. I compare its gap to `linear` with the gap on 100x40 and give the order. If it does not fall, I stop and tell you.
- **Own limiter per field on 100x40:** `linear` and own limiter are continued from 0.56 to 0.76 s so that both are settled. If they differ by more than the mesh change, the difference goes into u_q.

**#226:** your rule is in the ADR and the scorer (exactly one accuracy run per mesh counts; a void run needs a reason; all are listed). Self-test 33/33. The limiter now stands next to the time-step error as a cause of the baseline's error.

**One thing that may end up with Aniruddh:** GRI at 0.1 s. Between 100x40 and 200x80 our own solver changes by 1.1e-2 in OH and 7e-3 in CO there, so a 200x80 reference would be INCOMPLETE for those two at 0.1 s (the limit is 2.5e-3). I am running our solver on 400x160 to see whether a 400x160 reference would pass. Nothing is changed until I have that.

**O-028:** your guess is right, and I can show it. The 1e-2 is CH2CHO, C3H7 and CH, all below the absolute tolerance. The gated species are at 1e-3 or less at 0.02 s and 1.2e-4 or less from 0.05 s on, at every tolerance tried. TDAC's error is still missing: the first run for it crashed on a bug in my dump code (fixed), and the rerun is under way. The record comes before any O-029 pull request. I have tried two kernel ideas on a branch meanwhile; nothing is merged.

**New PRs:** #230 (ADR-0011 to Accepted, protected) and #231 (reference scripts and README, O-022).
