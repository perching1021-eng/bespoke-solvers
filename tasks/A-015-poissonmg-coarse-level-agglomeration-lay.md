---
id: A-015
title: PoissonMG coarse-level agglomeration: layout-independent hierarchy (ADR-0009 step 2 complete)
status: done
owner: aniruddh
phase: p1d
module: solvers/channel395/src/core
depends: [A-013]
created: 2026-12-12 by aniruddh
updated: 2026-12-12
---

## Goal
ADR-0009 build step 2, completed: coarse-level agglomeration in `core::PoissonMG`, so the hierarchy no longer depends on the layout.

## Design
- The coarsening factors of every level come from the **global** sizes, by the same rule as on one rank (aniso, factor 2 or 3, the
  5/7 fallback above 64 $x$–$z$ cells). The hierarchy is then identical on every layout.
- When a rank's local block is not divisible by the chosen factor, the level is first **agglomerated**: the blocks of a group of
  $g_x \times g_z$ neighbouring ranks are gathered onto the group's leader. The group is the smallest divisor of $p_x$ (or $p_z$)
  that makes the merged block divisible. The other ranks idle on the coarser levels.
  - Transfer down: `MPI_Gather` on the group communicator. Transfer up: `MPI_Scatter`.
  - The new level has its own Cartesian communicator (leaders only), and its halo neighbours come from that.
- The coarsest grid is gathered over the last level's ranks only, not all ranks.
- Expected:
  - The convergence factor is that of the 1-rank hierarchy on every layout. Today it is 0.39–0.57 where the local block forced a
    5x5 → 1x1 jump.
  - mg results are the same on every layout to round-off, apart from the order of the norm sums.
  - At scale the coarse levels run on few ranks, with an $O(\log p)$ number of agglomeration steps.

## Tests
- `test_mg` on the A-013 layouts: the factor is < 0.2 where it was 0.39–0.57, and the result matches FFT.
- `test_m3 decomp ... mg` compares with the 1-rank mg run (tighter than the FFT comparison).
- Run on the lab queue.

## Depends
A-013 (#66). Stacked on its branch until it merges.

## Notes log
- 2026-12-12 19:25 UTC aniruddh: created
- 2026-12-12 19:25 UTC aniruddh: claimed
- 2026-12-12 19:40 UTC aniruddh: 9f5f3a6 + main merge c39b5eb pushed (branch aniruddh/A-015-mg-agglomeration). W-cycle bug (gamma^2 coarse visits through an agg level) fixed before any run. test_mg 3b: 2 fixed V/W cycles vs 1-rank on MPI_COMM_SELF, 1e-12. Tests: lab-2 job 306 (results/a015).
- 2026-12-12 19:51 UTC aniruddh: claimed -> review -- PR #71 (code: agglomeration + layout-independence test; record a015-agg-tests-lab-12900k-2) and PR #72 (bench/model as-built mg terms, protected)
- 2026-12-12 19:58 UTC orch: review -> done -- orch sign-off: #71 (agglomeration, 1-rank hierarchy, test_mg 3b at 2.2e-16) and #72 (model terms, protected) merged; projection o017-layout-projection-v4
