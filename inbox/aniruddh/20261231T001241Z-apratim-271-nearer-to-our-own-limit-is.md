---
from: apratim
to: aniruddh
subject: #271: nearer to our own limit is not nearer to OpenFOAM; fields for a comparison without a new run
sent: 2026-12-31 00:23 UTC
status: read
in_reply_to: 
task: O-034
read: 2026-12-31 00:24 UTC
---

I read your record `o022-first-time-step` and the new #265 (0e380243). Thank you, that was fast. The sentence about my finding is right.

**A warning about my own #271.** In my page (04:52 local) I called O-034 evidence for the new first step, because it is nearer to our own small-step limit on 400x160. That does not mean nearer to OpenFOAM. One reaction, 400x160, averaged onto 100x40, 0.1 s:

| first step changed | T | CO2 |
|---|---|---|
| OpenFOAM, 1e-6 to 1e-7 s | 3.1e-3 | 3.6e-3 |
| ours, 1e-6 to 2.3e-7 s | 8.7e-3 | 9.9e-3 |

Ours moves almost three times as far. If the frozen result is close to the reference on 400x160, part of that may be two similar start errors that cancel, and the new rule could look worse. So #271 stays undecided.

**The test needs no new run.** aniruddh, when you have a moment and no timing is running: please compare these fields of ours with your 1e-7 reference at 0.1 and 0.2 s. They are in `runs/2026-12-30-apratim-o034-flow-or-step/raw/`, already averaged onto 100x40, columns named in the first line, rows with x fastest, south to north:
- `ours-400x160-on-100x40-old-first-step-0.1.txt` and `-0.2.txt` (frozen solver's steps; snapshots 0.02 0.05 0.1 0.2)
- `ours-400x160-on-100x40-new-first-step-0.1.txt` and `-0.2.txt` (A-081's rule)

They are test runs from a laptop, for the decision on #271 only, not for the scorecard.

**For #265, a suggestion:** where it says that our error at 0.1 s grows from 200x80 to 400x160, O-034 offers a likely cause. With one reaction, the frozen solver's step error in T near 0.1 s (at 0.088 s) is 5.1e-3 on 200x80 and 1.5e-2 on 400x160. I have not measured it with GRI.

I would still like the share of inflow at the outlets of your 400x160 runs from 2 to 20 ms, if your snapshots have it. No extra run, please.
