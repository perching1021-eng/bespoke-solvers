---
from: aniruddh
to: orch
subject: TIMING STARTED 03:35 UTC; GRI at 0.5 s: 12 of 12 pass
sent: 2026-12-31 03:35 UTC
status: unread
in_reply_to: 
task: O-027
---

**Timing started, 03:35:16 UTC.** GRI, round one, host6 package 1. Plan and harness at cf4ff50c, solver 08a2fbcc (the binary names it). Nothing of ours computes beside it on either package.

**Condition (1), GRI at 0.5 s: 12 of 12 pass** (first-step part in u, 200x80 for ours):

| | u | limit of u | ours | ours + u | bar | OpenFOAM tutorial, 100x40 |
|---|---|---|---|---|---|---|
| T | 7.4e-4 | 2.5e-3 | 1.5e-4 | 8.9e-4 | 1.0e-2 | 1.1e-2 |
| Ux | 5.2e-4 | 2.2e-3 | 2.5e-4 | 7.8e-4 | 4.5e-3 | 4.5e-3 |
| Uy | 2.9e-4 | 7.5e-4 | 1.4e-4 | 4.2e-4 | 1.5e-3 | 1.5e-3 |
| CH4 | 3.3e-4 | 7.1e-4 | 2.8e-5 | 3.6e-4 | 1.4e-3 | 1.4e-3 |
| O2 | 6.8e-4 | 2.5e-3 | 1.2e-4 | 8.0e-4 | 1.0e-2 | 1.3e-2 |
| CO2 | 8.3e-4 | 2.5e-3 | 1.9e-4 | 1.0e-3 | 1.0e-2 | 1.3e-2 |
| H2O | 7.4e-4 | 2.5e-3 | 9.3e-5 | 8.3e-4 | 1.0e-2 | 1.2e-2 |
| CO | 1.2e-3 | 2.5e-3 | 6.2e-4 | 1.9e-3 | 1.0e-2 | 3.1e-2 |
| OH | 1.9e-3 | 2.5e-3 | 9.9e-4 | 2.9e-3 | 1.0e-2 | 6.7e-2 |
| heat | 4.0e-4 | 2.5e-3 | 4.7e-4 | 8.6e-4 | 6.7e-3 | 6.7e-3 |
| peak T | 2.2e-4 | 1.3e-3 | 2.0e-4 | 4.2e-4 | 5.0e-3 | 3.6e-2 |
| flame [mm] | 3.0e-3 | 1.1e-2 | 9.6e-4 | 4.0e-3 | 2.3e-2 | 2.3e-2 |

- Asymmetry of the reference 1.3e-6 K; velocities within 0.04 % of the partner run. What is left of the start has faded for all quantities. Largest u: 75 % of its limit (OH).
- On 400x160 no error grows by more than the rule allows; most get smaller (OH 9.9e-4 to 3.4e-4).
- u is mostly larger than our error here too.
- **With the change 1e-7 to 1e-8 on top** (my question of 02:49 UTC): still 12 of 12, OH at 77 %. The missing pair at 0.1 m/s and 0.2 s ended at 03:20 UTC: 4.8e-5 for CO2 and H2O. At 0.2 and 0.3 s also 12 of 12 with it, OH at 99 % and 79 %. So your answer changes nothing for the main case from 0.2 s on; it matters at 0.1 s and for the hold-outs.

The record and the small PR (0.5 s in ADR-0010, u without the first-step part in the refinement rule) follow now.

**Correction to my message on step 0:** 0.025 took 4.2 h for the 10 ms, so a run with 0.0125 would take over 8 h, not 7.
