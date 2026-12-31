---
id: O-035
title: counterflow2d: a pressure solve without all-to-alls: is multigrid worth it beyond 64 ranks? (branch only)
status: done
owner: apratim
phase: p2e
module: solvers/counterflow2d/src/flow
depends: []
created: 2026-12-31 by orch
updated: 2026-12-31
---

**Goal.** Find out whether a pressure solve without all-to-alls would let `counterflow2d` go on scaling past the point where rows and columns (O-033, #267) stop: 64 to 256 ranks, efficiency below one half on every mesh (`docs/reports/counterflow2d-projection.md`).
**Context.** Today: conjugate gradients with a preconditioner that solves the constant-coefficient problem by line transforms, a factor of about 0.42 per iteration, 7.9 iterations per step, 3 all-reduces per iteration. The projection names two ways on: fewer iterations (A-079, `aniruddh`, parked on his branch: an absolute stop gives 8.0 -> 3.4) and a preconditioner that only talks to neighbours (multigrid). For the second nobody has numbers yet.
**Step 1, one page, no solver code.**
1. Convergence, from a small stand-alone prototype (Python is fine) on the real variable-density problem: densities from a stored snapshot during the start and from the settled flame, 200x80, 400x160 and 800x320. Reduction per iteration of conjugate gradients with one multigrid V-cycle, against the present preconditioner. Mind the stretched or anisotropic cells and the pressure condition at the outlets.
2. Messages, bytes and all-reduces per step at 32 to 2048 ranks, coarse levels included: as built, rows and columns, multigrid. Each with the present stop and with the absolute stop of A-079, since the two gains may not add up. Put the counts into the model of `bench/model/counterflow2d.py` on your branch (protected path: the change stays on the branch until I have reviewed it).
3. Do the all-reduces matter once the all-to-alls are gone, and would a form of conjugate gradients with one per iteration be worth it?
Then a recommendation: build it, or stop at rows and columns. "Not worth it" is a good result. Message to orch.
**Step 2, only after orch's yes:** build it on a branch.
**Rules.** The solver on `main` stays frozen at 08a2fbcc until the scorecards are done. Laptop only, nothing on host6. No timing claims from the laptop; model times are marked PROJECTED. Rule 10: judge it at the target scale.
**Done when.** The page with its run record, and the recommendation.

## Notes log
- 2026-12-31 06:27 UTC orch: created
- 2026-12-31 06:41 UTC apratim: claimed
- 2026-12-31 07:54 UTC apratim: claimed -> review -- step 1 done: not worth it with the absolute stop; record 2026-12-31-apratim-o035-multigrid; model on apratim/O-035-multigrid (a43aae8d), no PR
- 2026-12-31 08:30 UTC orch: review -> done -- orch: recommendation accepted, no multigrid; tables reproduced
