---
id: A-028
title: Multigrid process-grid chooser: modelled compute (span x row-length term) + halo instead of the span filter (A-027: auto picks the slower grid at stock/x4 np 4)
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/core
depends: [A-027]
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

**Why:** A-027 (`a027-blockshape-lab-12900k-4`) found that `run.dims=auto` with `poisson.solver=mg` picks the slower grid at np 4:
- stock 60x76x90: 4x1x1 (329 ns/cell/step) over 2x1x2 (320);
- x4: 4x1x1 (351) over 2x1x2 (317).

The cause is the span filter in `main.cpp` (only grids within 5 % of the best span). 2x1x2 has span 1.40 and 1.10, against 1.09 and
1.02, but its longer $x$ rows (30 / 60 against 15 / 30) more than pay for that on the current kernels (A-005's per-row SIMD, A-021,
A-023, A-024). On the old code (A-019) 4x1x1 was the faster one, so any fixed rule goes stale.

**One change:** replace the span filter with a modelled cost per step for each candidate grid, and pick the cheapest:
- compute $= c\,n\,S\,(1 + r_0/n_x)$, plus the existing α/β halo time;
- $n$ cells per rank, $S$ the span (`PoissonMG::spanRatio`), $n_x$ the block's $x$ cells;
- $c$ = `run.grid_mg_cell_s` (default 2.5e-7 s) and $r_0$ = `run.grid_mg_row_cells` (default 14), both hardware- and
  code-dependent config (rule 10);
- $r_0 \approx 14$ fits both A-027 pairs (14.5 and 14.2), and the model also ranks A-019's high-span cases correctly.

The chooser moves into `core` (testable). The span warning (A-022) stays.

**Measurement:**
- ctest: test_procgrid checks the picks on 60x76x90, 120x76x180 and 240x76x360 at np 2/4, and 40x50x30;
- timing: stock and x4 np 4 with auto against A-027's explicit 2x1x2 (same binary otherwise; expect equal within noise), and x16 np 4
  unchanged (2x1x2).

**Adopt:** auto picks the measured-faster grid in every A-027 / A-019 pair, and the results are unchanged (same grid as explicit).
It goes into a later card (scorecard v5, pre-registered).

## Notes log
- 2026-12-13 02:24 UTC aniruddh: created
- 2026-12-13 02:24 UTC aniruddh: claimed
- 2026-12-13 02:43 UTC aniruddh: claimed -> review -- PR #98 (12c9ec5); records a028-gridpairs-lab-12900k-4, a028-checks-lab-12900k-2
- 2026-12-13 02:56 UTC orch: review -> done -- PR #98 merged (orch review)
