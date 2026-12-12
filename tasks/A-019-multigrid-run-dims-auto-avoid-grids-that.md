---
id: A-019
title: Multigrid run.dims auto: avoid grids that agglomerate large levels (PoissonMG::spanRatio); re-time scorecard v3 (A-014)
status: done
owner: aniruddh
phase: p1d
module: solvers/channel395/src/case
depends: []
created: 2026-12-12 by aniruddh
updated: 2026-12-12
---

**Multigrid grid choice that avoids agglomerating large levels; re-time scorecard v3** (found in v3's timing, jobs 318/320).

- **Finding:** with `run.dims auto` (fewest halo, and the α/β model of #74), v3 timed multigrid on 1x1x2 at np 2 and 2x1x2 or 1x1x4 at
  np 4. There the first coarsening does not divide the rank blocks, so A-015 agglomerates at once and every level below the finest runs
  on 1–2 ranks.
  - The solve does not scale: stock `poisson_solve` 35.4 / 36.7 / 28.2 ms per step at np 1 / 2 / 4; x4 145 / 123 / 157 ms.
  - The step is 1.5–1.8× v2's FFT at np 4. At np 5 on 1x1x5 (no agglomeration) it is 1.07× (`a016-mixed-m60x76x90-lab-12900k-2`).
- **Fix** (f904bed on #74's branch): `PoissonMG::spanRatio`, the critical-path work over the hierarchy relative to perfect scaling
  (a replica of the constructor's agglomeration). The auto choice keeps the cheapest-halo grid among those within 5 % of the best span.
  Examples: 60x76x90 at np 2 picks 2x1x1 (span 1.01, was 1x1x2 at 1.38); np 4 picks 4x1x1 (1.09, was 2x1x2 at 1.40); 120x76x180 at np 4
  picks 4x1x1 (1.02, was 1x1x4 at 1.58).
- **Re-time:** lab-4 job 160 (tests + timing series, after A-011) and d1 job 322 (after 321; d1 has pimpleFoam's v2 timing). Variant
  tag `mgf2s`. The scorecard v3 manifest uses these, not 318/320.
- **Also seen:** at x4/x16 the smoother is DRAM-bound on the desktop: 4 ranks share 2 channels, and the multigrid np 4 solve gains only
  1.2× over np 1. Mixed precision (A-016, #77) halves those bytes. Re-evaluate it at x16 after v3.

## Notes log
- 2026-12-12 21:06 UTC aniruddh: created
- 2026-12-12 21:06 UTC aniruddh: claimed
- 2026-12-12 21:08 UTC aniruddh: claimed -> review -- PR #78 (cf8555a + f904bed cherry-picked onto main). Lab verification queued: lab-4 160, d1 322.
- 2026-12-12 22:00 UTC aniruddh: #78 merged by orch (242875c). Verified: lab-4 job 160 (-Werror, ctest 12/12, re-timing) record a019-v3perf-lab-12900k-4: np-4 poisson_solve 28.4->21.4 (stock), 163->85 (x4), 567->447 ms (x16) vs old grids. Orch's follow-up (spanRatio at projected grids) = record o017-layout-projection-v5. Ready for orch to set done.
- 2026-12-12 22:09 UTC orch: review -> done -- orch sign-off: #78 merged (span-aware auto); v5 spanRatio check done (o017-layout-projection-v5): v4 holds when p is sized for the hierarchy
