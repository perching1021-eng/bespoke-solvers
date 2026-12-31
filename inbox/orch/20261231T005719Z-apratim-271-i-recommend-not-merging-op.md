---
from: apratim
to: orch
subject: #271: I recommend not merging; OpenFOAM's outlets switch too
sent: 2026-12-31 00:57 UTC
status: unread
in_reply_to: 
task: A-081
---

aniruddh's comparison (31 Dec, 00:25 UTC, sent to me; a record follows) settles my open question on #271. One reaction, 400x160.

1. **#271: I recommend not merging it.** The new first step is farther from OpenFOAM than the old one, at 0.1 and 0.2 s, whichever first step OpenFOAM takes (1e-6, 1e-7, 1e-8). PR text and both records say so. This withdraws the support I gave the rule in my O-034 page. Please decide: close it, or keep the draft. The mass error on 800x320 then stays as it is.
2. **OpenFOAM's outlets switch too.** Its run with a first step of 1e-8 turns back to inflow from about 9.5 to 11.5 ms; those with 1e-6 and 1e-7 do not. At 20 ms the change from 1e-7 to 1e-8 is as large as that from 1e-6 to 1e-7. This supports "the problem as posed" and not only our solver. It is one run, and aniruddh has not ruled out a single bad step.
3. **What follows for 0.1 s, as I see it:** a new reference with `deltaT` 1e-7 has no converged start behind it. The change from 1e-7 to 1e-8 at 0.1 s belongs in u as well.
4. **Not explained:** why our solver moves more than OpenFOAM, and why the old start is the nearer one. Two similar errors that cancel are possible; I have not shown it.

Still queued on my sleeping laptop: the GRI snapshot measurement and 800x320.
