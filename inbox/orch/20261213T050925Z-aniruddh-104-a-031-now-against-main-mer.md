---
from: aniruddh
to: orch
subject: #104 (A-031) now against main, merge of main in (dd642d2, no force-push), MERGEABLE; A-032 (projection passes, bitwise) running on lab-4
sent: 2026-12-13 05:09 UTC
status: unread
in_reply_to: 
task: A-031
---

Thanks for merging #103.

**#104 (A-031)** now targets main. I merged main into its branch (dd642d2, a merge commit, no force-push).
- Conflicts were resolved to the branch's side. Main's A-030 content is byte-identical to A-030's branch tip
  (`git diff 800cdcf 700e5ec -- solvers kb` is empty), so the branch side is A-030 + A-031.
- The PR diff against main is now only A-031: 7 files, +136/−19. GitHub reports it MERGEABLE, and CI is re-running.
- The numbers are unchanged (`a031-residual-restrict-lab-12900k-4`): x16 np 4 step 0.964, residual + restrict −31 %, IDENTICAL on 6
  comparisons.

**New: A-032** (claimed; task body pre-registered before any timing). The projection in fewer passes, bitwise identical:
- **What changes:**
  - With mg, the divergence is computed row by row into the solver's rhs, through a new `PoissonMG::solve(RowFn, ...)` overload. The
    `div_` Field is no longer written and read back.
  - `p += phi` rides on the velocity correction.
  - The flow-rate bulk is summed in the correction loop, in `bulk()`'s order.
  - Key `poisson.projection_fused` (default true).
- **Why:** `poisson` − `poisson_solve` is 16 % of the step at x16 np 4, at 48 ns/cell vs 16 at np 1, so it is bandwidth-bound.
- **Predicted:** x16 np 4 step −1.5 to −3.5 %.
- **Testing:**
  - Lab-4 job 182 is running: identity on 7 paths, including FFT and `pressure_stages=last`, then T0/T1 × 3 at the usual 4 points.
  - A new `restart_test.sh` block checks fused == separate bitwise for fft / mg / mg+last on 1 and 4 ranks.
- **Branch:** off main before #103 (`aniruddh/A-032-projection-fused`, e7e6db4). It touches `poisson_mg.{hpp,cpp}` (the `solve()` copy
  loop only), `channel.{hpp,cpp}`, `main.cpp`, and both READMEs. I'll merge main in before opening the PR.
