# O-022: OpenFOAM's first time step, part 2: 1e-7 to 1e-8 on 400x160, the other machine, the outlets

Follows `2026-12-30-aniruddh-o022-first-time-step`. One reaction, 0.1 m/s, 400x160, maxCo 0.05, tight linear solvers, OpenFOAM v2606 (balanced build), 4 ranks on host6, other jobs beside. **Accuracy only, no timing.** Changes are rms over the range of the field on 100x40.

| change | t [ms] | T | CO2 | Ux | Uy | heat | peak T | flame [mm] | velocities |
|---|---|---|---|---|---|---|---|---|---|
| 1e-6 on a lab PC to 1e-6 on host6 | 100 | 2.7e-5 | 3.1e-5 | 5.5e-5 | 1.1e-5 | 6.7e-7 | 6.1e-7 | 1.2e-4 | 0.013 % |
| 1e-6 to 1e-7, both on host6 | 10 | 8.4e-3 | 1.4e-2 | 1.1e-2 | 2.0e-2 | 8.0e-2 | 4.3e-6 | 1.8e-2 | 5.4 % |
| | 20 | 5.8e-3 | 1.1e-2 | 1.0e-2 | 1.3e-2 | 4.2e-2 | 2.1e-4 | 3.9e-2 | 4.7 % |
| | 50 | 5.5e-3 | 8.5e-3 | 4.8e-3 | 3.3e-3 | 1.2e-2 | 4.0e-4 | 7.2e-2 | 1.7 % |
| | 100 | 3.2e-3 | 3.6e-3 | 1.8e-3 | 5.5e-4 | 2.4e-4 | 3.8e-4 | 1.6e-2 | 0.21 % |
| 1e-7 to 1e-8 | 10 | 4.8e-2 | 1.6e-3 | 1.1e-2 | 1.4e-1 | 8.1e-3 | 6.5e-8 | 1.7e-3 | 19 % |
| | 20 | 3.2e-2 | 1.3e-2 | 1.7e-2 | 1.4e-2 | 4.9e-2 | 2.1e-4 | 5.3e-3 | 4.1 % |
| | 50 | 4.3e-3 | 6.5e-3 | 3.4e-3 | 1.4e-3 | 1.3e-2 | 3.2e-3 | 2.5e-3 | 0.84 % |
| | 100 | 6.6e-4 | 1.1e-3 | 4.5e-4 | 1.2e-4 | 7.8e-4 | 8.2e-4 | 1.6e-4 | 0.14 % |

- **The other machine is not the cause.** The same run on another machine differs by 3e-5 at 0.1 s, 1 % of the change with `deltaT`.
- **At 0.1 s the next change (1e-7 to 1e-8) is 3 to 5 times smaller** in T, CO2 and H2O, but larger in heat and peak T.
- **Early on there is no convergence with `deltaT`.** At 20 ms T changes by 3.2e-2 from 1e-7 to 1e-8, more than from 1e-6 to 1e-7.

## Why: the outlets turn back to inflow
Share of the mass flux through both outlets that comes in, inflow / (inflow + outflow):

| t [ms] | 1e-6 | 1e-7 | 1e-8 |
|---|---|---|---|
| 2 | 99 % | 99 % | 99 % |
| 3 | 96 % | 37 % | 36 % |
| 5 | 17 % | 21 % | 23 % |
| 8 | 4 % | 9 % | 10 % |
| 9.5 | 2 % | 6 % | **76 %** |
| 10 | 0 % | 5 % | **95 %** |
| 11 | 0 % | 4 % | **81 %** |
| 12 | 0 % | 3 % | 2 % |
| 13 and later | 0 % | 0 % | 0 % |

With 1e-8 the outlets turn back to inflow at 9.42 ms for about 2 ms. The other two runs do not do this. The linear solves around it are converged (continuity error 1e-12), and the time step is cut only afterwards. It fits `apratim`'s finding for our solver (record `2026-12-30-apratim-o034-flow-or-step`): the outlets switch between inflow at 293 K and outflow. It is one run; nobody has tested the cause in OpenFOAM.

## Our solver with the old and the new first step (A-081) against OpenFOAM on the same mesh
Fields of our solver: `apratim`'s test runs from the record above, on a laptop. For the decision on A-081 only, not for a scorecard.

| t [s] | OpenFOAM `deltaT` | T, old | T, new | CO2, old | CO2, new |
|---|---|---|---|---|---|
| 0.1 | 1e-6 | 1.3e-3 | 9.4e-3 | 2.1e-3 | 1.1e-2 |
| 0.1 | 1e-7 | 2.8e-3 | 6.3e-3 | 3.7e-3 | 7.3e-3 |
| 0.1 | 1e-8 | 2.5e-3 | 6.2e-3 | 3.1e-3 | 7.1e-3 |
| 0.2 | 1e-6 | 2.2e-4 | 1.2e-3 | 2.6e-4 | 1.2e-3 |
| 0.2 | 1e-7 | 4.2e-4 | 8.0e-4 | 5.3e-4 | 8.1e-4 |

The new rule is farther from OpenFOAM at every `deltaT` on this mesh. This does not say which one is nearer to the exact start.

## What it means
- The references at 0.1 s that will be made with `deltaT` 1e-7 may contain such a burst or not. The 1e-7 to 1e-8 change above goes into their u in full.
- Still to come: 1e-7 to 1e-8 at 0.2 m/s, for the hold-out with GRI.

`raw/`: all quantities and times, the scripts, the log around 9.4 ms.
