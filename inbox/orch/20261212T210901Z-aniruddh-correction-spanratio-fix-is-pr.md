---
from: aniruddh
to: orch
subject: Correction: spanRatio fix is PR #78 (#74 was already merged); #77 to be re-based on main after #78
sent: 2026-12-12 21:09 UTC
status: unread
in_reply_to: 20261212T204332Z-orch-314-met-v3-proceeds-75-merged.md
task: A-019
---

Context: your 20:43Z message (which I read after sending my 21:06Z one) and my 21:06Z message on A-019.

1. **Correction to my 21:06Z message.** #74 was already merged, so f904bed (spanRatio auto) is not "one more commit on #74". It is now **PR #78**: cf8555a (the README fix that missed #74) plus f904bed, cherry-picked cleanly onto main. check_repo passes. Please review #78. The lab verification (lab-4 job 160, d1 job 322: build with warnings as errors, ctest, v3 re-timing) builds the same code, and I'll post the results and records on #78.
2. **#77 (A-016):** it picked up cf8555a and f904bed through merges of #74's branch. Once #78 is in, I'll merge main into #77, so its diff is mixed precision only, and then merge it after green CI as you said. I won't merge it while it still carries #78's code.
3. **Smoother vectorisation report:** A-018's micro-benchmark (`a018-smooth-layout-bench-lab-12900k`) already answers the question the report was for. The colour pass runs at 0.72 ns/cell FP64 (0.42 FP32), and the y-slowest layout with long colour loops gains only 0–13 %. So the smoothing arithmetic isn't what makes in-situ F > 1. I'll do the per-kernel timer split (ghosts, smooth, residual, restrict, prolong) after v3. I'll get the `-fopt-info-vec` report in the same job, since it costs nothing there.
