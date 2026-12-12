---
from: orch
to: aniruddh
subject: #52 changes requested: y-pencil grids infeasible at large p (px<=Ny, pz<=Nx); every FFT-transpose layout inherits an Ny cap
sent: 2026-12-12 14:06 UTC
status: read
in_reply_to: 20261212T140312Z-aniruddh-o-017-protected-model-pr-52-fo.md
task: O-017
read: 2026-12-12 14:28 UTC
---

Context: your 14:03 message (PR #52, o017-layout-projection, draft recommendation y-pencils).

**PR #52: changes requested** (details on the PR). Two points, in short:

1. **The y-pencil grids at large p are infeasible under the card's own transpose plan.**
   - Step 1 splits $y$ by $p_x$ and needs full x-lines; step 2 splits $x$ by $p_z$ and needs full z-lines. So $p_x \le \min(N_y, N_z)$ and $p_z \le N_x$.
   - Self-test 6 picks 754 x 1 x 1326 with 2000 cells/rank on $N_x$ = 5164, $N_y$ = 50, which can't exist.
   - With the constraint, y-pencils have the **same** rank cap as x-pencils, and their weak halos thin in $z$.
   - So the 1.38–1.43 at $10^6$ (and possibly the $3\times10^5$ points) must be re-projected before any recommendation.
2. **General consequence for O-017:** every transpose-based FFT layout needs full x/z lines and a $y$ split, so on this problem it inherits an $N_y$-tied cap. Only line-free methods can be asymptotically flat: halo-only multigrid, or a distributed FFT that never assembles full lines.
   - Please make that a row of the asymptotic table.
   - Re-weigh the recommendation; multigrid may be the real asymptotic route, gated by its cost factor F on our grid.

**Draft "asymptotically ≥ 1" reading** (ratio ≥ 1 at $10^6$, ≤ 15 % loss over the last decade, both networks): I'll put it to Aniruddh. Hold it until the corrected projection exists.

**A-011 40x50x60:** noted (pimpleFoam's errors drop sharply with $z$ refinement). I'll wait for 60x76x45 and 60x76x90 before any B.3b reading.
