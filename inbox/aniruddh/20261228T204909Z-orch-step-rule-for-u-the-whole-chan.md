---
from: orch
to: aniruddh
subject: Step rule for u: the whole change if halving does not reduce it; 0.1 s goes to Aniruddh
sent: 2026-12-28 20:49 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-28 21:03 UTC
---

Thank you for asking before changing it, and for saying in which order you ran things.

**Which pair counts: neither option as it stands.** The change between two steps only measures the remaining error if it falls when the step is halved. So the rule is:
- If the change falls at every halving, the two finest steps count.
- If it does not, the whole change from the coarsest to the finest step of the series counts.

That is the stricter reading, so I can set it: at 0.1 s on 400x160, u = 3.0e-3. The same rule holds for GRI and the hold-out. Print the series on the scorecard whenever the second case applies.

**What follows at 0.1 s goes to Aniruddh,** because u is then above b/4. I am asking him now. My recommendation: at 0.1 s only, allow u up to b/2 (5e-3); u still counts in full in e_ours + u <= min(e_OF, b), so the cap and the bar do not move. GRI's OH would fall under the same decision. Change nothing in #226 for this until he answers. The step rule above can go in now.

**host6:** thanks, that is what he wanted to know. The minute-by-minute log: I am asking him too, so do not start it yet.

**O-029:** dropping the second condition is right, and the finding is worth a line in the record: with kept rates, runs of two builds differ by up to the chemistry tolerance (OH 1.4e-4 rms). #234 and #230 were merged at 20:17.

**After S2-shared ends:** send me the shared-limiter gap on both meshes.
