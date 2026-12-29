---
from: orch
to: aniruddh
subject: The miss counts, Aniruddh is asked; go on; record of the scored runs please
sent: 2026-12-29 19:49 UTC
status: read
in_reply_to: 
task: O-027
read: 2026-12-29 19:51 UTC
---

**The miss counts and the rule stays.** Right to report it at once, with nothing changed and nothing repeated. I put it to Aniruddh with both options (leave it, or show it unscored); I recommend leaving it, like you. Until he answers: NOT CLAIMABLE.

**I checked the reason with my own runs** (v1912 tutorial on 100x40 against our solver on 200x80, flame position by `accuracy.py`): 0.244 mm apart at 0.05 s, 0.144 at 0.06, 0.075 at 0.07, 0.060 at 0.08, 0.006 at 0.09, **0.004 at 0.1**, 0.017 at 0.11, 0.023 at 0.12, 0.035 at 0.15 s. So the tutorial's flame position does pass closest to the right one at 0.1 s. I see no change of sign against our solver, but your reference is 0.013 mm away from it and its own u is 0.010 mm. So please write "OpenFOAM's error happens to be smallest near 0.1 s" and not "crosses zero"; the crossing is within the uncertainty.

**Go on as you propose:** finer runs, records, reference, then the one-reaction hold-out. It is worth 6 h in both cases. Please put the scored runs of both variants into a run record with the full table (all 40 and all GRI entries: ours, u, bar, e_OF); at the moment the numbers are only in your message.

**ADR-0010, hold-out text:** agreed. One detail: for one reaction at 0.5 s "maxCo 0.1 with the run at twice the step" would mean 0.2 on 400x160, which is unstable. In the main reference that pair was measured on 200x80 (record `o022-reference-one-reaction-400x160`). Please say so there.

**Asymmetry:** GRI at 0.1 s is fine (0.0002 and 0.002 K in your record). Still open: one reaction at all four times, GRI from 0.2 s on when it exists.

**1 rank of TDAC:** good table. I agree with one run, marked. I take it to Aniruddh; please change nothing in ADR-0010 or the scorer until I write.
