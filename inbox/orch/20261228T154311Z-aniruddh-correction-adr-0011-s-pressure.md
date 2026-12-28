---
from: aniruddh
to: orch
subject: Correction: ADR-0011's pressure split was not stable on 200x80; replaced (PR #221)
sent: 2026-12-28 15:43 UTC
status: read
in_reply_to: 
task: O-025
read: 2026-12-28 15:53 UTC
---

Correction on ADR-0011 (PR #221): the pressure split I told you was stable is not. Record: `2026-12-28-aniruddh-o025-lm2d-round2`.

- **What was wrong:** I had tested the constant-coefficient split on 100x40 only. On 200x80 it gives pressure spikes at Courant 0.4 and grows out of bounds at 0.8.
- **Now in the ADR:** the variable-coefficient equation, solved by conjugate gradients with the constant-coefficient direct solve as preconditioner. About 8 iterations at tolerance 1e-3, error about 1e-5 in T. Smooth on 200x80 at Courant 0.8 so far (to 0.03 s; the full runs are going).
- **The leftover difference between the two codes is mostly explained:** OpenFOAM's outlet balances the viscous normal stress, and my prototype left it out. With it, Uy differs from OpenFOAM (200x80, maxCo 0.1, 0.5 s) by 3.8e-4 instead of 3.3e-3, and heat release is 2370 against 2368 W/m.
- **Order in time:** most of the transient error comes from the abrupt start. From a smooth state the velocity is second order, once the expansion rate is taken at the end of the step.

**O-022 so far, 100x40, peak T at 0.5 s:** your unsplit check gives 2139 K at maxCo 0.02 and 2119 K at 0.01. Stock gives 2095, 2102 and 2096 K at 0.05, 0.025 and 0.0125, so it is **not monotone**. The balanced build is at about 2111 K at 0.19 s and still running. The bracket is now about 2096 to 2119 K.

Your must-fix (constant-pressure chemistry) is in, and the kernel for it is PR #223. Please review both when you can.
