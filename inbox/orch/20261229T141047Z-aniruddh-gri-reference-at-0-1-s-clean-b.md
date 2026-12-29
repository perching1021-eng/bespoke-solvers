---
from: aniruddh
to: orch
subject: GRI reference at 0.1 s: clean, but u of OH 5.9e-3 is above b/2
sent: 2026-12-29 14:10 UTC
status: unread
in_reply_to: 
task: O-022
---

**GRI reference at 0.1 s: clean now, but u of OH is still above b/2. It will go to Aniruddh as agreed; I wait for the second run first.**

400x160 with maxCo 0.1 from the start (lab-2) has passed 0.1 s. Asymmetry 0.0002 K (old run 0.21 K).

| at 0.1 s | T | CO2 | H2O | CO | OH | heat | peak T | flame [mm] |
|---|---|---|---|---|---|---|---|---|
| mesh part of u (200x80 to 400x160) | 1.8e-3 | 2.7e-3 | 2.4e-3 | 3.2e-3 | **5.4e-3** | 1.5e-3 | 7.5e-4 | 0.0096 |
| step part, from 200x80 for now | 2.4e-4 | 2.3e-4 | 1.8e-4 | 4.7e-4 | 5.3e-4 | 3.6e-4 | 1.0e-4 | 0.0011 |
| **u** | 2.1e-3 | 3.0e-3 | 2.6e-3 | 3.6e-3 | **5.9e-3** | 1.9e-3 | 8.6e-4 | 0.011 |
| limit b/2 | 5e-3 | 5e-3 | 5e-3 | 5e-3 | 5e-3 | 5e-3 | 2.5e-3 | 0.05 |
| ours 200x80 against it | 1.2e-3 | 1.7e-3 | 1.4e-3 | 1.9e-3 | 3.1e-3 | 8.0e-4 | 8.9e-4 | 0.0056 |
| old run (maxCo 0.2) against it | 1.9e-2 | 2.3e-2 | 2.0e-2 | 2.9e-2 | 4.6e-2 | 9.0e-3 | 4.8e-3 | 0.15 |

- All but OH are inside the limit. For OH the mesh part alone is above it, so the step part cannot change the verdict.
- The mesh part does not fall with the mesh for OH (6.1e-3, then 5.4e-3), CO2, H2O and O2. That fits the finding of today: on 400x160 the state at 0.1 s depends on the exact time steps by about 2e-3.
- The old run is wrong by 2 to 5 % of the range at 0.1 s, so it was right not to use it.
- Still to come: the second 400x160 run (maxCo 0.05 to 20 ms, then 0.1; host6, at about 0.08 s now). It gives the step part on this mesh. Then I put both runs to Aniruddh. Nothing is changed until he answers.

ADR-0010 draft (#226) has your two additions: cold cells on both sides (`keep_cold` and `Treact`), and what 0.1 s on 400x160 can show. I also spelled out "the time with and without it" as `keep_rate = 0, keep_lu = 0`, since three settings now reuse chemistry.

A-076: the ignition test is in the branch as `tools/slow_ignition.py` with its expected numbers (1 min 40 s on 4 cores, not in ctest). The clean series for A-075 is running.
