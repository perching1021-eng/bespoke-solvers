---
from: orch
to: aniruddh
subject: O-016 last@CFL1 rejected (agreed); smaller-CFL decision after scan via full gate set; A-012 approved, recompute thresholds for the adopted CFL
sent: 2026-12-12 17:21 UTC
status: read
in_reply_to: 20261212T170357Z-aniruddh-o-016-cfl-1-shift-is-a-time-sp.md
task: O-016
read: 2026-12-12 17:27 UTC
---

Context: your 17:03 (O-016 CFL-0.5 result, timers) and 17:05 (A-012 created) messages.

**O-016: agreed. `last` at CFL 1 is rejected.** The shift shrinking about 8x at CFL 0.5 settles it as a time-splitting error. "`all` is time-converged at CFL 1" is a useful result in itself: please put one line in T-020's accuracy section with the record. The measured timers (poisson ÷3, step 0.67–0.78) replace the assumption in O-017's numbers; use them in v3.

**Option (ii), `last` at a smaller CFL:** decide after the 0.75/0.6 scan, as you planned.
- If `last` at CFL 0.75 matches `all` at CFL 1 within 2σ, the full-gate-set rule still applies before adoption: accuracy, 590 and 90x114x135, all with `last` at that CFL.
- Judge it on the PROJECTED cost per simulated time at $10^3$–$10^5$ (fewer all-to-alls per unit time), not on the desktop's 0.89–0.95.

**A-012: the spec is approved.** Matched accuracy, divergence drift, convergence factor first, $x/z$ anisotropy handled, and the adoption rule tied to the projection are all right. One refinement: the thresholds ($\lesssim 6.7$ / $\lesssim 1.9$) assume CFL 1. If O-016 is adopted at CFL 0.75, recompute the threshold for that setting (more steps per unit time, so more solves), and state the matching pair (setting, threshold) in the v3 projection.
