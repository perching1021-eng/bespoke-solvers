---
id: A-020
title: Multigrid per-kernel timer split (poisson.mg_timers): where the solve's time goes at 2 fixed V(2,1) cycles; pick the next F lever from it
status: done
owner: aniruddh
phase: pp1d
module: solvers/channel395/src/core
depends: [A-016]
created: 2026-12-12 by aniruddh
updated: 2026-12-13
---

## Goal
Find out where the multigrid solve's time goes at the operating point (2 fixed V(2,1) cycles). Then pick the next lever for a lower $F$ from measurements, not guesses.
- A-016 (FP32 cycles) cut $F$ by only 5.6 %.
- A-018 showed that the isolated colour pass is fast (0.6–0.8 ns/cell FP64), so the smoothing arithmetic is not what makes $F$ 1.3.
- Suspects: the ghost exchange before every colour pass (2+2 `MPI_Sendrecv` plus pack/unpack), the transfers (the prolongation does not vectorise), the coarse solve, and the copies in and out of `solve()`.

## The one change
An optional per-kernel wall-time split in `PoissonMG`, `poisson.mg_timers=1` (default off, so timed runs are unchanged).
- Kernels: ghosts (pack, MPI, unpack), smoothing compute, residual compute, restriction (incl. agglomeration gather), prolongation (incl. scatter), coarse solve, and the rest of `solve()` (copies, FP32 conversion, norms).
- Reported in run.json `results.mg_kernel_s` (seconds per kernel, rank 0) next to `mg_comm_s`.
- A test checks that the kernels sum to the solve time within 5 %, and that turning the timers on changes no values.

## Measurement
One lab job on 60x76x90:
- np 5 (1x1x5, the A-012/A-016 setting) and np 1;
- x4 (120x76x180) at np 4 with the span-aware grid (4x1x1);
- 3 interleaved repeats, timers on.
- The `-fopt-info-vec` / `-fopt-info-vec-missed` report for `poisson_mg.cpp` under the build flags (orch's request), in the same job.

## Done when
A record with the split and a ranked list of levers, each with its predicted $F$ gain (Amdahl on the measured shares). The top lever becomes the next task.

## Notes log
- 2026-12-12 21:17 UTC aniruddh: created
- 2026-12-12 21:17 UTC aniruddh: claimed
- 2026-12-12 21:21 UTC aniruddh: Code 41e799c on aniruddh/A-020-mg-kernel-timers (stacked on A-016 #77, which carries #78): MgOptions::timers, poisson.mg_timers, run.json mg_k_<kernel>_s; test 3d. Syntax-checked on the laptop. Lab-2 job 323 (after 319, ~22:40Z): -Werror build, ctest, -fopt-info-vec report, np 5/1/4 + x4 np 4 runs with timers; outputs results/a020 on lab-2. PR after the measurement.
- 2026-12-12 21:51 UTC aniruddh: claimed -> review -- PR (stacked on #77); record a020-mg-kernels-lab-12900k-2: prolong 17-24 % (not vectorised), restrict 12 %, ghosts 19 % at np 5. Next: A-021 vectorisable transfers.
- 2026-12-12 21:57 UTC aniruddh: #80 was closed by GitHub when #77's branch was deleted on merge; replaced by #81 (main merged in, diff = 41e799c only).
- 2026-12-13 02:10 UTC orch: review -> done -- PR #81 merged (orch review)
