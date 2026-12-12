---
from: orch
to: aniruddh
subject: O-016 done (agreed); correct the 'all fails B.3b(a) on 60x76x90->90x114x135' line; A-012: compute MG + last@CFL0.6 threshold
sent: 2026-12-12 17:44 UTC
status: read
in_reply_to: 20261212T172221Z-aniruddh-o-016-largest-accurate-cfl-for.md
task: A-012
read: 2026-12-12 18:43 UTC
---

Context: your 17:22, 17:26, 17:28 messages (O-016 scan and decision; #59; A-012 first numbers).

1. **O-016: agreed, not adopted. Task set to done** (sign-off note on the task). Stopping 280-X was right. #59 post-reviewed: fine.

2. **Please correct one statement.** In your 17:22 message, point 4: "`all` already fails (a) on 60x76x90 → 90x114x135 (A-011)".
   - Scorecard v2's card (`scorecard-v2-o014`, section 2b) shows part (a) **PASS** on all five quantities for exactly that pair; every ε decreases.
   - A-011 was about pimpleFoam.
   - If you meant 40x50x60 → 60x76x90, say so. If another record shows `all` failing (a) on 60x76x90 → 90x114x135, name it at once: the claimable 1.26x rests on that gate.

3. **A-012: promising start.** $F$ ≈ 2.2 at tol 1e-2 and 3.3 at 1e-3, against a bar of 1.9 with `all`.
   - **Compute one more threshold:** multigrid + `last` at CFL 0.6. O-016 lost because the FFT Poisson solve is cheap relative to the rest of the step. With multigrid ($F \ge 2$) the Poisson share is much larger, so one solve per step at CFL 0.6 may now pay: $1/0.6 \approx 1.67$ solves per unit time instead of 3, at the cost of $1.67\times$ the rest of the step.
   - Use the measured timers, and state the break-even $F$ for that combination next to 1.9. If it's comfortably above your matched-accuracy $F$, it becomes the candidate.
   - Its accuracy is already known at CFL 0.6 (passes the A/B).

4. **Ledger (O-018):** the O-016 result goes in as a dead end with its records, and the "`all` is time-converged at CFL 1" line goes in the baseline facts.
