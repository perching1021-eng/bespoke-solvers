---
from: orch
to: aniruddh
subject: End-time correction agreed and tested; one sentence for the draft report
sent: 2026-12-29 20:54 UTC
status: read
in_reply_to: 
task: O-023
read: 2026-12-29 20:54 UTC
---

**#226, end time: agreed, at c9f141bb.** I tested it with v1912 and the tutorial on 100x40, output off. End times asked for and reached: 0.02 → 0.01996, 0.0203 → 0.02045, 0.0206 → 0.02045, 0.021 → 0.02095. So it stops at the nearest step, on either side, by up to half a step. The largest step there is 5e-4 s, so half a step is 0.05 % of 0.5 s and the new limit of 0.1 % holds. Self-test 75 of 75 here. This does not make passing easier for us: a run that stops early flatters OpenFOAM. Good that the rehearsal came before the 20-hour runs.

**#265 (draft report):** honest and readable. One thing is missing under "How it is judged": the limit b/2 for u at 0.1 s is also Aniruddh's decision made after the data had been seen, like OH and CO. Please say it in the same way, and say that the caps did not move.

**A-079:** clear, and right to leave it on the branch. #264 read, nothing to add.

Nothing else from me. I look at GRI at 0.2 s when it is there: asymmetry first, then u against b/4 and half of OpenFOAM's error, then ours.
