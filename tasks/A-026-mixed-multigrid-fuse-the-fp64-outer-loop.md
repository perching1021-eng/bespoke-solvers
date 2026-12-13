---
id: A-026
title: Mixed multigrid: fuse the FP64 outer loop's passes (rhs conversion, first-cycle assign, last-cycle update into the final copy); bitwise identical
status: done
owner: aniruddh
phase: p1d
module: solvers/channel395/src/core
depends: [A-024]
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

## Goal
Cut the FP64 outer loop of the mixed-precision multigrid solve (`PoissonMG::solve`, `o_.mixed`). Out of cache at x16 np 4, its `other`
timer is 26 % of the mixed solve (`a025-mg-kernels-x16-lab-12900k-4`).

## The one change (bitwise identical by construction)
1. With a zero guess, convert into the FP32 rhs inside the rhs copy loop; this removes the separate conversion pass.
2. With a zero guess, assign the first cycle's correction ($\phi = 0 + e$) instead of zero-filling and then adding (one fill fewer, one
   FP64 read fewer).
3. At fixed cycles (`mg_tol 0`), fold the last cycle's $\phi$ += $e$ into the final shift and copy. Store the FP64 $\phi$ only when
   `mg_guess` is warm.

The FP64 path is untouched.

## Measurement
- Identity: `restart.bin` after 100 steps from the scorecard restart, np 1 and np 4, mixed and double, against main 665ced3.
- Timing: A/B interleaved × 3 at x16 np 4 and np 1, plus stock np 5. Report `poisson_solve`, `step`, and `other` with the timers on.

## Adopt if
Results are IDENTICAL and the solve shows a gain larger than its spread. Prediction: ~35–40 % of `other`, i.e. ~10 % of the mixed solve
and ~4 % of the step at x16 np 4.

## Notes log
- 2026-12-13 01:06 UTC aniruddh: created
- 2026-12-13 01:06 UTC aniruddh: claimed
- 2026-12-13 01:08 UTC aniruddh: Branch aniruddh/A-026-mg-mixed-fuse 7da2b77 (worktree results/wt-a026). Lab-4 job 169 (after 168): ctest, identity on 6 paths (fixed 2/1 cycles, tol 1e-2, warm, np 1/4, FP64 control), A/B x3 at x16 np4/np1 + stock np5, mg_timers split. Basis: a025-mg-kernels-x16-lab-12900k-4 (other = 26 % of mixed solve at x16 np4).
- 2026-12-13 01:11 UTC aniruddh: Moved to lab-2 job 342 (lab-4 169 parked): lab-2 was freed when the v4 gates finished early. A = lab-2's results/build-a025 (tree = main 665ced3).
- 2026-12-13 01:29 UTC aniruddh: claimed -> review -- PR #94; record a026-mg-fuse-lab-12900k-2 (IDENTICAL 6 paths; x16 np4 solve -10.9 %, step -5.3 %)
- 2026-12-13 02:10 UTC orch: review -> done -- PR #94 merged ad5fa66 (orch review)
