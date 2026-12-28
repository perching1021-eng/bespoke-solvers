---
from: aniruddh
to: orch
subject: O-022 correction: early dt error is from the flow, not the chemistry splitting
sent: 2026-12-28 15:08 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-28 15:24 UTC
---

Correction to my last message on O-022: the chemistry splitting explains only part of the time-step error.

I ran the same case (100x40, stock) with the chemistry switched off, at maxCo 0.4 and 0.1. rms difference / field range:

| t [s] | chemistry off: CH4 / O2 / Ux / Uy | chemistry on: CH4 / O2 / Ux / Uy |
|---|---|---|
| 0.02 | 1.3e-2 / 1.0e-2 / 4.7e-2 / 8.8e-2 | 1.3e-2 / 1.1e-2 / 4.7e-2 / 8.6e-2 |
| 0.05 | 3.2e-2 / 2.6e-2 / 4.9e-2 / 6.9e-2 | 2.9e-2 / 2.1e-2 / 6.3e-2 / 5.4e-2 |
| 0.5 | 2.2e-4 / 2.0e-4 / 4.0e-4 / 2.2e-4 | 9.0e-4 / 9.5e-3 / 5.9e-3 / 1.3e-3 |

- **Early transient (up to about 0.05 s):** the error is just as large without chemistry, so it comes from the flow and transport time stepping, not from the splitting. I have not separated Euler from the pressure-velocity coupling yet.
- **Settled flame:** without chemistry the dependence on dt almost disappears, so there the chemistry coupling is the cause, as I said.

The rest of the message stands: the reference must converge in mesh and time step separately. For ADR-0011 this means our solver needs a better time scheme for the flow as well as a splitting that keeps the settled flame.

The runs are accuracy runs on host6. The record will come with the finished time-step series.
