# O-022 / O-023: GRI reference at 0.5 s; the frozen solver passes all 12 entries there

- **Reference:** OpenFOAM v2606 (balanced chemistry, scheme `linear` for species and enthalpy, tight linear solvers), GRI, 0.1 m/s, 400x160, maxCo 0.05 to 20 ms, then 0.1. Continued from 0.2 to 0.5 s on host6, 8 ranks, other jobs beside; ended 31 December 2026, 03:30 UTC. **No timing.**
- **Ours:** the scored runs of 08a2fbcc on 200x80 and 400x160 (record `scored-accuracy-08a2fbcc`), and the one on 100x40 (record `tutorial-mesh-08a2fbcc`). Not run again.
- **u:** mesh part from 200x80, step part from the 400x160 pair at 0.2 s and the 200x80 pair at 0.5 s, plus OpenFOAM's first time step (the change at 0.2 s, record `o022-first-time-step`).

| 0.5 s | u | limit of u | ours, 200x80 | ours + u | bar | ours, 400x160 | OpenFOAM tutorial, 100x40 |
|---|---|---|---|---|---|---|---|
| T | 7.4e-4 | 2.5e-3 | 1.5e-4 | 8.9e-4 | 1.0e-2 | 1.3e-4 | 1.1e-2 |
| Ux | 5.2e-4 | 2.2e-3 | 2.5e-4 | 7.8e-4 | 4.5e-3 | 1.6e-4 | 4.5e-3 |
| Uy | 2.9e-4 | 7.5e-4 | 1.4e-4 | 4.2e-4 | 1.5e-3 | 1.1e-4 | 1.5e-3 |
| CH4 | 3.3e-4 | 7.1e-4 | 2.8e-5 | 3.6e-4 | 1.4e-3 | 3.4e-5 | 1.4e-3 |
| O2 | 6.8e-4 | 2.5e-3 | 1.2e-4 | 8.0e-4 | 1.0e-2 | 1.2e-4 | 1.3e-2 |
| CO2 | 8.3e-4 | 2.5e-3 | 1.9e-4 | 1.0e-3 | 1.0e-2 | 1.5e-4 | 1.3e-2 |
| H2O | 7.4e-4 | 2.5e-3 | 9.3e-5 | 8.3e-4 | 1.0e-2 | 1.3e-4 | 1.2e-2 |
| CO | 1.2e-3 | 2.5e-3 | 6.2e-4 | 1.9e-3 | 1.0e-2 | 2.2e-4 | 3.1e-2 |
| OH | 1.9e-3 | 2.5e-3 | 9.9e-4 | 2.9e-3 | 1.0e-2 | 3.4e-4 | 6.7e-2 |
| heat | 4.0e-4 | 2.5e-3 | 4.7e-4 | 8.6e-4 | 6.7e-3 | 5.4e-5 | 6.7e-3 |
| peak T | 2.2e-4 | 1.3e-3 | 2.0e-4 | 4.2e-4 | 5.0e-3 | 2.2e-5 | 3.6e-2 |
| flame [mm] | 3.0e-3 | 1.1e-2 | 9.6e-4 | 4.0e-3 | 2.3e-2 | 8.2e-4 | 2.3e-2 |

- **12 of 12 pass.** Largest u: 75 % of its limit (OH); without the first time step 57 %. ours + u uses at most 29 % of the bar (OH).
- Reference: asymmetry of T 1.3e-6 K, largest velocities within 0.04 % of the partner run, what is left of the start has faded in every quantity.
- Refinement: from 200x80 to 400x160 CH4 and H2O grow slightly, by at most 4e-5 and far less than u; nothing breaks the rule.
- On the tutorial's own mesh, 100x40, ours also passes 12 of 12; ours + u uses at most 79 % of the bar (OH, 7.9e-3).
- Trace species: ours 7 of 52 off by more than 1 % of their range, none by more than 10 % (without reuse of chemistry 1 and 0); the tutorial 50 and 13 on 100x40, 46 and 9 on 200x80.
- **u is larger than our own error in 11 of 12 quantities (all but the heat release).** The table shows that we are close to the reference, not how close to the truth.
- OpenFOAM's next first step, 1e-7 to 1e-8 s, is not in u by the present rule. With it on top (change at 0.2 s: 4.8e-5 for CO2 and H2O) still 12 of 12, OH at 77 % of its limit.

GRI is still not claimable: 0.1 s is INCOMPLETE until its new reference exists, and the hold-out with GRI has not been run.

`raw/evaluation-all-times.txt`: all times, also the tutorial mesh and one reaction.
