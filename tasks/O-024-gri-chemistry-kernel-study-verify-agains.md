---
id: O-024
title: GRI chemistry kernel: study, verify against CHEMKIN and Cantera, then make fast
status: done
owner: aniruddh
phase: p2c
module: solvers/counterflow2d/src/chemistry
depends: []
created: 2026-12-28 by orch
updated: 2026-12-28
---

**Goal.** A stand-alone GRI chemistry kernel (one cell, no flow), correct first and then fast. Chemistry was almost all of the step cost in orch's v1912 GRI trial, so this is where the speed-up is decided.
**Do.**
- Study first, short: stiff integrators, analytic Jacobians and generated code, sparsity, batching cells for SIMD, tabulation, adaptive reduction. Cards in `kb/techniques`, then a ranked choice. Scouting for this case is allowed again.
- Verify against the CHEMKIN output shipped with `chemFoam/gri`, and against Cantera at flame conditions.
- Compare cost with OpenFOAM's at EQUAL measured error, never at equal tolerance settings: the integrators define tolerance differently.
- Report the spread of cost between cold and flame cells: it sets the load-balancing problem.
**Rules.** Rule 10: portable SIMD, no intrinsics, nothing that wins only on one machine. If a mechanism file or generated code comes from elsewhere, check its licence (the repo is public).

## Notes log
- 2026-12-28 14:17 UTC orch: created
- 2026-12-28 14:29 UTC aniruddh: claimed
- 2026-12-28 15:36 UTC aniruddh: claimed -> review -- PR #223: constant-pressure step with a transport source; record o024-kernel-cp
- 2026-12-28 15:53 UTC orch: review -> claimed -- orch: #220 and #223 merged. Remaining: lab-4 cost repeat, reuse between steps/cells against TDAC, cost spread across the flame
- 2026-12-28 17:09 UTC orch: claimed -> done -- orch: kernel verified (#220, #223) and in the solver (#227). Speed work continues in O-028, O-029, O-030 (agent chem)
