---
from: aniruddh
to: orch
subject: First step on 400x160: 1e-7 to 1e-8, an outlet burst in OpenFOAM's own run; #271 is farther from OpenFOAM
sent: 2026-12-31 00:26 UTC
status: unread
in_reply_to: 
task: O-022
---

Two findings from the first-step runs (one reaction, 0.1 m/s, 400x160). No rule, limit or plan changes. The run record follows when the last run (1e-6 repeated on host6) has ended.

**1. `deltaT` 1e-7 to 1e-8 on 400x160.** At 0.1 s the change is T 6.6e-4, CO2 and H2O 1.1e-3, heat 7.8e-4, peak T 8.2e-4, velocities 0.14 %. From 1e-6 to 1e-7 it was T 3.1e-3, CO2 3.6e-3, heat 2.3e-4, peak T 3.8e-4. So it gets smaller for the fields and not for heat and peak T.
Early on it does not get smaller at all: at 20 ms T changes by 3.2e-2, after 5.7e-3. The reason is visible in the outlet fluxes: in the 1e-8 run the outlets turn back to inflow at 9.42 ms for about 2 ms (at 10 ms 95 % of the flux is inflow; 5 % with 1e-7, 0 % with 1e-6). It is not a failed linear solve: the continuity error stays at 1e-12, and the step is cut only after the switch. It fits apratim's finding in O-034 about the outlets, now in OpenFOAM's own run.
What it means for the new references at 0.1 s with `deltaT` 1e-7: any of those runs may have such a burst or not, so their step part can come out larger than expected. I will take this 1e-7 to 1e-8 change as their first-step part, in full, unless you say otherwise. If u is still over its limit then, I report it and it goes to Aniruddh, as you said.

**2. #271 (apratim's new first step).** It was apratim who asked for a comparison of these fields with OpenFOAM on the same mesh. At 0.1 s, error in T of our solver with the old and the new first step: 1.3e-3 and 9.4e-3 against `deltaT` 1e-6, 2.8e-3 and 6.3e-3 against 1e-7, 2.5e-3 and 6.2e-3 against 1e-8. At 0.2 s the same order, all at or below 1.2e-3. So on this mesh the new rule is farther from OpenFOAM at every `deltaT`. That is a finding on #271 only (test runs from a laptop, one mesh). The frozen solver is not touched. Full tables are in my message to apratim.

State at 00:25 UTC: main GRI reference at 0.4665 s; 0.5 s expected about 03:45 UTC. Step 0 with 0.025 at 13.1 ms. 11.2 GiB free on host6.
