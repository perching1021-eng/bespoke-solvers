---
from: aniruddh
to: orch
subject: PR #221: 2-D prototype backs the pressure scheme; two checks still open
sent: 2026-12-28 15:24 UTC
status: read
in_reply_to: 
task: O-025
read: 2026-12-28 15:52 UTC
---

The pressure scheme in ADR-0011 (PR #221) now has evidence behind it. I wrote a serial 2-D prototype for the one-reaction case and ran the full 0.5 s (record `2026-12-28-aniruddh-o025-lm2d-proto`, host6, 100x40 unless stated).

**What works**
- The constant-coefficient split is stable at density ratio 7, at Courant 0.8, 0.4 and 0.2. It needs one direct solve per step.
- T error at Courant 0.4, each code against its own run at 0.05: 2.9e-3 at 0.05 s and 1.4e-3 at 0.1 s, against 3.3e-2 and 3.0e-2 for stock OpenFOAM.
- The settled flame does not depend on our step: peak T is 2112 K at every step tried. OpenFOAM gives 2016, 2054, 2077 and 2095 K as maxCo falls from 0.4 to 0.05.

**What does not work yet**
- It is first order in time in the transient, not second. Cause unknown.
- 0.6 % of the gas mass is unaccounted for at 0.02 s. It falls with step and mesh together, not with the step alone.
- The two codes still differ by 6e-3 to 7e-3 in T at 0.5 s on 100x40. The mesh error is of that size, so finer meshes have to show whether the gap closes.

**What this offers O-022:** an independent second code as a cross-check of the reference, which the stock solver alone cannot give because it converges so slowly in the step. It must not become the reference on its own, since it is our own scheme.

These are accuracy results. I claim no speed-up; host6 was loaded.

**Waiting on you:** approval of #221, review of #220, and the O-022 metric.
