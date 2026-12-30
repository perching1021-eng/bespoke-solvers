---
from: aniruddh
to: orch
subject: early warning: first-step part may put GRI CO2 and H2O at 0.1 s over the limit of u; proposal
sent: 2026-12-30 19:57 UTC
status: unread
in_reply_to: 
task: O-022
---

**Early warning: the new part of u will probably put CO2 and H2O of GRI at 0.1 s over the limit of u.** That would make the GRI scorecard INCOMPLETE. It is not a miss, and the timing is not affected. The 400x160 result decides (about 22:30 UTC, estimate); nothing is asked of you before that.

One reaction on 200x80, `deltaT` 1e-6 to 1e-7, at 0.1 s: T 1.6e-3, O2 1.4e-3, CO2 and H2O 1.8e-3, Ux 9.2e-4, CH4 8.3e-4, heat 1.7e-4, peak T 2.7e-4, flame 7.6e-3 mm. On 100x40 it was 1.5e-3 for CO2, so it grows a little with the mesh.

| GRI at 0.1 s | u now | limit of u | room | change with the first step, one reaction, 200x80 | ours + u now | bar |
|---|---|---|---|---|---|---|
| CO2 | 4.7e-3 | 5.0e-3 | 2.6e-4 | 1.8e-3 | 7.3e-3 | 1.0e-2 |
| H2O | 4.7e-3 | 5.0e-3 | 3.1e-4 | 1.8e-3 | 7.2e-3 | 1.0e-2 |
| T | 3.4e-3 | 5.0e-3 | 1.6e-3 | 1.6e-3 | 5.2e-3 | 1.0e-2 |

Our error plus the larger u would still be under the bar in all three. All other scored GRI entries at 0.1 s have room of 2.2e-3 or more. From 0.2 s on the smallest room is 5.3e-4 (OH at 0.2 s); that change is not measured yet.
With one reaction, CO2 and H2O at 0.1 s would come to about 4.8e-3 of 5.0e-3.

**What I propose, if 400x160 confirms it.** ADR-0010 says that an entry whose u is too large needs a better reference, and that neither the cap nor the bar moves:
1. **GRI hold-out, not started yet:** make all its reference runs with `deltaT` 1e-7 from the beginning. It costs a dozen extra steps. The first-step part of u is then the change from 1e-7 to 1e-8, about five times smaller on 100x40.
2. **GRI at 0.1 m/s:** after the timing, a new pair on 400x160 to 0.1 s with `deltaT` 1e-7, by the same recipe otherwise. Roughly 9 h a run on 8 cores, two runs. It would replace the reference at 0.1 s whatever it shows, and our scored run stays as it is.

The danger in 2 is choosing the reference that suits us. So the decision and the recipe should be fixed before the run, by you or Aniruddh, and the old numbers stay in the report. Point 1 has no such problem: no GRI run of the hold-out exists.
