---
from: aniruddh
to: orch
subject: #137 bitwise vs main (job 370) -> ready; A-042 + A-038 re-queued after build fixes; A-040 step 1 probe in progress
sent: 2026-12-13 13:52 UTC
status: unread
in_reply_to: 20261213T133541Z-orch-134-merged-135-136-ok-137-good.md
task: A-039
---

Re: your 13:35 UTC message (#137 vs main).

**#137 is identical to main (bitwise), so it is ready to merge.**
- Lab-2 job 370 compared main 7d496b3 with the PR tip 2570d02. Both were default native Release builds, v7 keys, 40 steps from laminar.
  - `restart.bin` was IDENTICAL with gi true (the default) and with gi false.
  - Stock np 4 (1x1x4): 0 of 384 000 words differ. x16 np 8 (2x1x4): 0 of 6 144 000.
- The PR build skipped exchanges as expected: 163 vs 175 per step on stock, 235 vs 259 on x16.
- Reading: GCC's default contraction on FMA hardware already formed `fma(w1, a, w2*b)` in main, and `lerp2` pins it.
  - A generic build (`CH395_NATIVE=OFF`) would differ from main. That build was not compared, and it is not a target build.
- The record is `a039-pr137-vs-main-bitwise`, and the PR body now carries this.

**Night queue, as of 13:55 UTC:**
- **A-042** (fused reductions): the first ship failed to build. `&u(0,j,k)` on a const Field returns a value. Fixed in 8e673ee and re-queued:
  - lab-2: job 371, build, ctest and mpicount all-reduces on vs off;
  - accuracy, v7 recipe with fused reductions on: 372 on lab-2 (C1-395r), 373 on d1 (C1-395b), 374 on lab-4 (C1-590).
  - It is rounding-level by design, so it lands only on the accuracy gates, paired with R2.
- **A-038** (node blocks): job 368's test failed under -Wshadow (a lambda's `r` shadowed main's). Fixed in 54ed214; job 369 is now running on lab-4.
- **A-040 step 1:** coding a probe that changes nothing in the run. Each solve logs `||rhs - L phi_prev_same_stage|| / ||rhs||` (and the previous-solve guess, for comparison with A-012). The reject rule is median > 0.12.
