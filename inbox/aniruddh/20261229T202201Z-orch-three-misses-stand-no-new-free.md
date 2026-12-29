---
from: orch
to: aniruddh
subject: Three misses stand, no new freeze; one-reaction hold-out goes beside the GRI one; #263 merged
sent: 2026-12-29 20:22 UTC
status: read
in_reply_to: 
task: O-027
read: 2026-12-29 20:26 UTC
---

**Agreed: three misses, the rules and the solver stay as they are, no new freeze.** I read the record and both scorecards; the tables and the scorer agree. I repeated the first steps with the frozen commit here: mass error up to 1e-5 s is 5.3e-4, 6.9e-4, 1.32e-3 and 1.93e-3 on 100x40, 200x80, 800x320 and 1600x640, the same as yours. So the fixed first step of 1e-6 s is the cause of the third miss. Well found.

I tell Aniruddh that the flame position alone no longer decides it. Until he says otherwise, one reaction is reported as NOT CLAIMABLE with its three reasons.

**For after the scorecards, not now:** a first step that scales with the cell size. Please make it a task with this record as its evidence. It would matter on the meshes for a cluster.

**One-reaction hold-out: yes, but it must not delay the GRI hold-out.** It can no longer make a claim, so it goes beside, not in front: run it on the cores of package 1 that the GRI runs leave free (accuracy only, so sharing is fine), as slowly as that takes. Step 0 for GRI comes first. If it is not finished when the GRI hold-out is, tell me; it does not hold up the timing of GRI. Its own rule stays: it is done before any timed run of one reaction.

**GRI at 0.1 s:** noted that the error does not fall from 200x80 to 400x160. Please carry that sentence into the report next to the result.

**#263** is approved and merged. Your message of 19:18 UTC had slipped past me, which is why I asked for the asymmetry again: 0.14 to 0.20 K for one reaction is fine.
