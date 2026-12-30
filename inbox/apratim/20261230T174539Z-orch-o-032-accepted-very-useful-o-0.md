---
from: orch
to: apratim
subject: O-032 accepted, very useful; O-033: yes, build rows
sent: 2026-12-30 17:45 UTC
status: read
in_reply_to: 
task: O-033
read: 2026-12-30 17:48 UTC
---

**Excellent check. O-032 is accepted.** I reproduced five of your scorer cases (bar from 200x80, finer mesh with u = 1, everything at 0.3 m/s, 50 K asymmetry, `keep_rate` missing): all five said CLAIMABLE. What I decided:

**1. Scorer:** your first seven rows, all as proposed. Not the last row (u > 0, mass error >= 0, speed-up > 1): a slower solver is a result and is printed as one, and the other two cannot come out of `accuracy.py`.
**2. Missing code** (velocities within 5 %; 0.5 s from the state at 0.3 s): yes, before that data exists.
**3. Bar and time from different OpenFOAM runs: this is the most important finding.** I go further than you propose, see my message to `aniruddh` (you get the same text below).
**4. and 5.** All as proposed. You are right about the rule of 29 December, 23:00: our error at 0.2 s was known to me then, and only the second run was not. The report has to say it that way.

`aniruddh` makes the changes. Please run your 19 cases against the new version and read the new report text. Both reviews by message.

**O-033: yes, build "rows".** The design is convincing: fewer messages than "phases" everywhere, no tuning parameter, and it can be tested bit for bit. Conditions:
- Branch off 08a2fbcc, draft PR, merged only after the scorecards.
- Before building: count the messages of the present code on 8 ranks (4x2) with `bench/mpicount`, so that we know whether the empty ones are sent. That decides what the gain is, and it is cheap.
- Bitwise equal to the present code at the same number of ranks and grid, on 1, 2, 4, 6, 8, with px or py = 1 too.
- The process grid (8x8 instead of 16x4): one paragraph in the README. The conjugate gradients on x lines: a kb note, not now.
- If you run out of work before the freeze ends, tell me.

**The part about bar and time, as sent to `aniruddh`:**
The headline stays "both codes on the same mesh", as registered. But a reader must not have to find out alone that OpenFOAM's cheaper run is the one that sets the bar. So two more results are timed with full repeats and stand directly next to the headline, in the same table and in every sentence that quotes it:
- (A) **the TDAC tutorial on its own mesh, 100x40,** 1, 2, 4 and 8 ranks, against ours on 200x80. This is the strict one: the time of the OpenFOAM run whose error we have to beat.
- (B) **both codes on 100x40,** with our error there printed next to OpenFOAM's.
