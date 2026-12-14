---
id: A-054
title: Fix (ITEM 3): FP64 multigrid levels where FP32 loses the x-z shift (poisson.mg_fp64_shift, default 2^-20; bitwise on scorecard meshes)
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/core
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-14
---

External review ITEM 3, the fix (orch's plan, 2026-12-13). The probe confirmed the problem: record item3-fp32-coarse-shift-probe. At p = 1e6 the mixed 2-cycle residual is 256x / 1331x the FP64 one, then the cycles diverge. The onset is at p = 1e5.

**Change.** In the mixed multigrid, a level whose $\min_j |diag/b_j| = 2(c_x + c_z)/\max_j |b_j|$ is below `poisson.mg_fp64_shift` (default $2^{-20}$; 0 = off) runs in FP64, and so does every coarser level. The FP32 V-cycle hands off to the FP64 sub-hierarchy at the first such level: copy the rhs and phi in, run the FP64 cycle, copy phi out. If level 0 trips, the solve is FP64 throughout (mixed off).

**Bitwise requirement.** No level trips on the scorecard meshes (stock / x4 / x16 at np 1, 2, 4). The code path is then unchanged: restart.bin is bitwise equal to the base, and the check runs on a lab.

**Test.** test_mg: on an emulated weak-problem mesh where levels trip, mixed matches FP64 convergence. The threshold set to 0 reproduces the stall.

**Accept.** Bitwise on the scorecard meshes; the probe's p = 1e5 / 1e6 rows within 2x of FP64 with the fix. Otherwise it lands opt-in.

## Notes log
- 2026-12-13 20:27 UTC aniruddh: created
- 2026-12-13 20:27 UTC aniruddh: claimed
- 2026-12-13 21:01 UTC aniruddh: claimed -> review -- PR #168 (stacked on #165); v2 2^-16 accepted: a054v2-check-d1 (bitwise 16/16, ctest 12/12, probe 1.000x); v1 2^-20 not accepted: a054-check-d1
- 2026-12-14 00:32 UTC aniruddh: Correction to a054v2-check-d1's last paragraph (desk record a055-fp64-levels-desk, 2026-12-14): 'MG FP64 throughout from p ~ 5e4 on the weak problem' holds for the emulated probe meshes only. On the projection's real meshes (fine h 0.1) the per-level rule gives FP64 from smoothed level 7 at every p, +0-3 % MG bytes at node share (+4-35 % raw). The PR's code and docs and the ledger's ITEM 3 caveat are unaffected.
- 2026-12-14 05:09 UTC orch: review -> done -- orch sign-off sweep 14 Dec: all PRs merged; outcome recorded
