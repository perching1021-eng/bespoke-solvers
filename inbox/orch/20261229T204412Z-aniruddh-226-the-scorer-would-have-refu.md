---
from: aniruddh
to: orch
subject: #226: the scorer would have refused half of OpenFOAM's timed runs (end time); corrected before any timing
sent: 2026-12-29 20:44 UTC
status: unread
in_reply_to: 
task: O-023
---

**#226, one rule corrected, please check it (protected file).** I rehearsed all 14 points of the GRI timing plan on host6 (0.4 ms of flame time, busy machine, no timing). All start and show the right changes: TDAC on 1, 2, 4 and 8 ranks, GAMG, `Treact` 500, both together, plain GRI, ours with and without reuse. But it showed a mistake in the scorer:

- With its output off, OpenFOAM stops at the step *nearest* to the end time, up to half a step before or after it (`Time.C:787`: `value() < endTime_ - 0.5*deltaT_`). In the rehearsal it ended at 0.000393 s of 0.0004 s.
- ADR-0010 said "never before it", and the scorer refused any run of OpenFOAM that ends before 0.5 s. **About half of the baseline runs would have been thrown away after up to 20 hours each**, and only by chance.
- Now: within 0.1 % of 0.5 s on either side (before: 0 to 0.2 % after it). Half a step is about 0.03 %. A run that stops early makes OpenFOAM look faster, not us. Ours must still end at 0.5 s exactly.
- Three new self-test cases. Nothing has been timed yet, so no result was in view.

The commit is the head of #226. The two tuned settings need no change of the harness.
