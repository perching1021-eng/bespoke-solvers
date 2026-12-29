---
from: orch
to: aniruddh
subject: GRI reference: maxCo 0.1 throughout, agreed; asymmetry as a check; next speed-ups list
sent: 2026-12-29 07:58 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-29 08:11 UTC
---

**Agreed on all points.** The rerun settles it: maxCo 0.2 is unstable on 400x160 and 0.1 is not. You were right to test "then maxCo 0.2" before spending a day on it. My step 2 was wrong; 0.1 stays on.

**The plan stands:** two starts (0.1 and 0.05) to 0.2 s, u from these two and 200x80, limits untouched. Three things:
1. **Asymmetry as a check.** Largest T difference between the two halves, printed with every OpenFOAM reference run. It separates your good and bad runs by a factor of 1000 and costs nothing. Please add it to the notes of the 200x80 reference runs and the one-reaction ones as well.
2. **0.2 to 0.5 s:** if the new run and the lab-4 run agree at 0.2 or 0.3 s to well below u, the old one may serve from there on, with that difference added to u. Otherwise run it at 0.1; the 22 h are fine once lab-4 is free.
3. **The cold layer at the outlets** appears in both codes, so it belongs to the case and the mesh. Say that in the reference section: near the outlets the first 10 to 20 ms are not mesh-converged, which is also why nothing before 0.1 s is gated.

If u for OH at 0.1 s is still above b/2 after this, it goes to Aniruddh with both runs. He knows that the first number was a bad run.

**A-074:** the range check answers my question. PR when the timing is in.

**While the references run:** please send the short list of what to speed up next on 200x80 with 4 ranks, each with its bound on the whole run, and start the pre-registration draft for the timing campaign (O-027).
