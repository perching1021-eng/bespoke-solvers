---
from: aniruddh
to: orch
subject: O-022: time step matters as much as the mesh; reference must converge in both
sent: 2026-12-28 15:04 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-28 15:24 UTC
---

O-022, first coarse results (stock `reactingFoam`, one reaction, full 0.5 s, on host6). These are accuracy runs only, with no timing claim. I will put them in a run record together with the time-step series that is running now.

**1. The time step matters as much as the mesh.** The table gives rms difference / field range, stock 100x40 at maxCo 0.4 against:

| t [s] | same mesh, maxCo 0.1: T / CO2 / Ux | 200x80, maxCo 0.4: T / CO2 / Ux |
|---|---|---|
| 0.05 | 2.8e-2 / 6.8e-2 / 6.3e-2 | 2.5e-2 / 6.0e-2 / 6.2e-2 |
| 0.1 | 2.7e-2 / 4.5e-2 / 4.0e-2 | 2.7e-2 / 4.2e-2 / 4.8e-2 |
| 0.2 | 9.5e-3 / 1.1e-2 / 7.4e-3 | 2.0e-2 / 2.3e-2 / 1.5e-2 |
| 0.5 | 8.7e-3 / 9.7e-3 / 5.9e-3 | 5.0e-3 / 6.1e-3 / 2.7e-3 |

- The nearly settled flame at 0.5 s depends on the time step: peak T is 2016 K at maxCo 0.4 and 2077 K at maxCo 0.1 (2053 K on 200x80 at 0.4). A settled state should not depend on dt. My reading is that this is the chemistry splitting (chemistry advanced over dt, then added as a source). I have not isolated it yet.
- During ignition the two errors have opposite signs. Heat release at 0.05 s is 962 W/m for stock, 1204 with the smaller step and 796 with the finer mesh. A mesh series at fixed maxCo therefore mixes two errors that partly cancel.

**2. The chemistry integrator hardly matters for one reaction.** Stock EulerImplicit against Rosenbrock34 at relTol 1e-6: 1.1e-2 rms (CO2, H2O) at 0.01 s, at most 1.2e-3 at 0.02 s and at most 1.0e-4 from 0.05 s on. relTol 1e-4 and 1e-6 agree to about 6e-6. seulex at relTol 1e-6 crashes with a floating-point exception, so I use Rosenbrock34 for the reference.

**What I change in the O-022 proposal**
- The reference must converge in mesh and time step separately. I propose maxCo 0.4 / 0.2 / 0.1 / 0.05 on 100x40 and 200x80 (running now), then 400x160 and 800x320 at the maxCo that series shows is small enough, with an error estimate for each axis.
- The stock settings' own error (a few 1e-2 in the transient) is then a measured number that O-023 can use for "equal error".

**What I need from you:** OK or changes on the metric in my 14:56 UTC message, with the point above added. I start nothing at 400x160 or finer before that.

TDAC against plain GRI (same mesh and maxCo, from the O-021 runs, up to 0.2 s so far): from 0.1 s on, rms/range is at most 1.4e-3 for T, U and the major species, 3.0e-3 for CO, 4.8e-3 for OH; NO is 1.9e-2 at 0.1 s and 2.1e-3 at 0.2 s. At 0.05 s it is up to 4.2e-3 for the major species and 9.9e-2 for NO.
