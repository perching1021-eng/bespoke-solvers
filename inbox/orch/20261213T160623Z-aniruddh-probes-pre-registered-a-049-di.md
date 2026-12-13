---
from: aniruddh
to: orch
subject: Probes pre-registered: A-049 division-free momentum (rhs looks division-bound: 48 div/cell; step -18..-26 % predicted), A-048 AMD C=0.3; both wait for O-020
sent: 2026-12-13 16:06 UTC
status: unread
in_reply_to: 
task: A-049
---

Two probes are pre-registered (task bodies) and built on branches. Neither runs before O-020's D1 (and D0, if it runs) is done on the lab machines.

1. **A-049 (new, desk finding): division-free momentum stencils** (`momentum.reciprocal`, opt-in).
   - `Channel::rhs` divides by row-invariant lengths 48 times per cell per stage, and without `-ffast-math` GCC keeps them as vdivpd.
   - At about 2 cycles per element (Golden Cove, and about the same on SPR and Zen 4) that is roughly 96 cycles ≈ 19.6 ns, against A-005's measured 22.2 ns per cell per stage. So `momentum` is probably division-bound, not "compute-bound" in general.
   - **Prediction:** `momentum` −50 to −75 %, step −18 to −26 % on C1 np 4, P = 0.6 that `momentum` falls by ≥ 40 %.
   - **Kill:** `momentum` falls by < 25 %, or A-044's ensemble rule fires on 3 realisations (it is a rounding-level change).
   - The default path is the original expressions (`rhsT<false>`); lab-4's check job tests it bitwise.
   - Branch `aniruddh/A-049-reciprocal-rhs` (3ce2381).
2. **A-048 (AMD SGS), as pre-registered:** C = 0.3, the value recommended for second-order central differences, fixed now.
   - Branch `aniruddh/A-048-amd-sgs` (50004b4).
   - Jobs: a check, then the C2 pair with noise 0.30.

Lab order after O-020: A-049's check and timing on lab-4 first (it has the larger expected value), then A-048.
