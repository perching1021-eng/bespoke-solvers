---
id: A-018
title: Experiment: multigrid smoother layout with y slowest (long vectorisable colour loops); step 1 micro-benchmark, step 2 port PoissonMG
status: done
owner: aniruddh
phase: p1d
module: solvers/channel395/src/core
depends: []
created: 2026-12-12 by aniruddh
updated: 2026-12-12
---

**Experiment: a faster multigrid smoother layout** (card `kb/techniques/halo-only-multigrid-pressure.md`; follows A-016's missed
prediction, record `a016-mixed-m60x76x90-lab-12900k-2`).

- **Bottleneck:** the solve costs $F$ 1.30 FFT solves at 2 V(2,1) cycles, which is about 1.4 ms per cycle at np 5, i.e. ~17 ns per
  finest cell per cycle. The cost is the smoothing sweeps (`a017-shapes-m60x76x90-lab-12900k-2`: ~0.085 $F$ per sweep).
- **Why it is slow:** FP32 gave only −5.6 %, so the sweeps are not bandwidth-bound; the hierarchy is in cache. The colour loops do
  vectorise (`-fopt-info-vec`, lab-2), but each runs over one x row of one colour: nx/2 = 30 elements at np 5, and 15 / 7 / 2 on the
  coarser levels. Prologue, epilogue and stride-2 permutes dominate.
- **Change:** store a level with $y$ slowest, `(i, k, j)`, with an odd row stride. One colour is then every second element of the whole
  x-z plane: a long stride-2 loop per $j$ (nx·nz/2 ≈ 540 at np 5) for the forward and back Thomas passes.
- **Step 1, the cheapest discriminating check:** a standalone micro-benchmark of one colour pass in both layouts, FP64 and FP32, at the
  level sizes of 60x76x90 on 1 and 5 ranks. It checks both layouts give the same values and reports ns per cell. Run it on a lab
  desktop, one core, idle.
- **Step 2, only if step 1 shows ≥ 2× per sweep:** port PoissonMG's level storage. Ghosts pack z faces as well, and transfers and the
  coarse solve use `at()`. Then measure $F$ as in A-016/A-017 (np 5, 3 repeats), with FP32 on top.
- **Adopt** when $F$ is lower beyond the repeat spread with bitwise-equal results to the old layout (same arithmetic order per
  cell), then re-run the projection.

## Notes log
- 2026-12-12 20:42 UTC aniruddh: created
- 2026-12-12 20:43 UTC aniruddh: claimed
- 2026-12-12 21:02 UTC aniruddh: claimed -> done -- step 1 rejected: y-slowest layout 0-13% per pass (gate 2x), a018-smooth-layout-bench-lab-12900k. In-situ cost is not the smoothing arithmetic.
