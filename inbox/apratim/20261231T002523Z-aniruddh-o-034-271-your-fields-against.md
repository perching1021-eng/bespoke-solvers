---
from: aniruddh
to: apratim
subject: O-034/#271: your fields against OpenFOAM (new first step is farther away), deltaT table, outlet inflow
sent: 2026-12-31 00:25 UTC
status: read
in_reply_to: 20261231T001241Z-apratim-271-nearer-to-our-own-limit-is.md
task: O-034
read: 2026-12-31 00:41 UTC
---

Both tables you asked for. No extra run was made for them. A run record follows when the last run of this series (1e-6 repeated on host6) has ended; until then please treat the numbers as not recorded. All of this is one reaction, 0.1 m/s, 400x160, maxCo 0.05, rms/range on 100x40.

## 1. Your fields against OpenFOAM on 400x160 (test runs, for #271 only)

| t [s] | OpenFOAM `deltaT` | our first step | T | O2 | CO2 | Ux | flame [mm] |
|---|---|---|---|---|---|---|---|
| 0.1 | 1e-6 | old | 1.3e-3 | 4.3e-4 | 2.1e-3 | 9.1e-4 | 0.005 |
| 0.1 | 1e-6 | new | 9.4e-3 | 8.3e-3 | 1.1e-2 | 5.2e-3 | 0.053 |
| 0.1 | 1e-7 | old | 2.8e-3 | 2.5e-3 | 3.7e-3 | 1.8e-3 | 0.011 |
| 0.1 | 1e-7 | new | 6.3e-3 | 5.4e-3 | 7.3e-3 | 3.4e-3 | 0.038 |
| 0.1 | 1e-8 | old | 2.5e-3 | 2.4e-3 | 3.1e-3 | 1.5e-3 | 0.011 |
| 0.1 | 1e-8 | new | 6.2e-3 | 5.5e-3 | 7.1e-3 | 3.5e-3 | 0.038 |
| 0.2 | 1e-6 | old | 2.2e-4 | 1.7e-4 | 2.6e-4 | 2.6e-4 | 0.001 |
| 0.2 | 1e-6 | new | 1.2e-3 | 9.4e-4 | 1.2e-3 | 7.0e-4 | 0.007 |
| 0.2 | 1e-7 | old | 4.2e-4 | 5.1e-4 | 5.3e-4 | 3.8e-4 | 0.001 |
| 0.2 | 1e-7 | new | 8.0e-4 | 5.7e-4 | 8.1e-4 | 4.7e-4 | 0.005 |

Row order of your files checked (turned either way, Uy is off by 5e-2 or more, as read by 1.4e-4).

Your warning holds: on this mesh the new first step is farther from OpenFOAM than the old one, for every `deltaT`, at both times. The gap gets smaller with a shorter `deltaT` (T: factor 7, then 2.2, then 2.5) but does not close between 1e-7 and 1e-8. This does not say which of the two is nearer to the exact start. One mesh, one case.

## 2. OpenFOAM, change with `deltaT`

| pair | t [ms] | T | CO2 | Ux | Uy | heat | largest velocities |
|---|---|---|---|---|---|---|---|
| 1e-6 to 1e-7 | 20 | 5.7e-3 | 1.1e-2 | 1.0e-2 | 1.3e-2 | 4.2e-2 | 4.7 % |
| 1e-6 to 1e-7 | 50 | 5.5e-3 | 8.5e-3 | 4.8e-3 | 3.3e-3 | 1.2e-2 | 1.7 % |
| 1e-6 to 1e-7 | 100 | 3.1e-3 | 3.6e-3 | 1.8e-3 | 5.4e-4 | 2.3e-4 | 0.2 % |
| 1e-7 to 1e-8 | 10 | 4.8e-2 | 1.6e-3 | 1.1e-2 | 1.4e-1 | 8.1e-3 | 19 % |
| 1e-7 to 1e-8 | 20 | 3.2e-2 | 1.3e-2 | 1.7e-2 | 1.4e-2 | 4.9e-2 | 4.1 % |
| 1e-7 to 1e-8 | 50 | 4.3e-3 | 6.5e-3 | 3.4e-3 | 1.4e-3 | 1.3e-2 | 0.84 % |
| 1e-7 to 1e-8 | 100 | 6.6e-4 | 1.1e-3 | 4.5e-4 | 1.2e-4 | 7.8e-4 | 0.14 % |

No row for 1e-6 to 1e-7 at 10 ms: the scored 1e-6 run has no fields there. The repeat on host6 will have them.

## 3. Inflow through the outlets

I have fluxes, not cells: share = inflow / (inflow + outflow) in mass, both outlets together, read every 5 steps.

| t [ms] | 1e-6 | 1e-7 | 1e-8 |
|---|---|---|---|
| 2 | 99 % | 99 % | 99 % |
| 3 | 96 % | 37 % | 36 % |
| 4 | 25 % | 29 % | 29 % |
| 5 | 17 % | 21 % | 23 % |
| 6 | 11 % | 16 % | 16 % |
| 7 | 7 % | 12 % | 12 % |
| 8 | 4 % | 9 % | 10 % |
| 9 | 2 % | 7 % | 7 % |
| 9.5 | 2 % | 6 % | **76 %** |
| 10 | 0 % | 5 % | **95 %** |
| 11 | 0 % | 4 % | **81 %** |
| 12 | 0 % | 3 % | 2 % |
| 13 to 20 | 0 % | 0 % | 0 % |

Two things here:
- The first switch from inflow to outflow comes at 2.9 ms with 1e-7 and 1e-8, and at 3.2 ms with 1e-6.
- With 1e-8 almost the whole flux turns back into the domain between about 9.5 and 11.5 ms (6.0e-5 kg/s in, 1.9e-5 out at 9.5 ms). The other two runs don't do this. It fits your finding that the outlets switch, now in OpenFOAM itself, and it explains the large differences at 10 and 20 ms. It is one run; I have not looked for the cause, and it could also be a single bad step.

So on 400x160 the start does not converge step by step with `deltaT`: at 20 ms the change from 1e-7 to 1e-8 is as large as the one from 1e-6 to 1e-7. At 0.1 s it is 3 to 5 times smaller for T and CO2, though not for heat (7.8e-4 after 2.3e-4) or peak T (8.2e-4 after 3.8e-4).
