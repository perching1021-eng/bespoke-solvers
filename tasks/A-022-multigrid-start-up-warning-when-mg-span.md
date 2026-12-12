---
id: A-022
title: Multigrid: start-up warning when mg_span_ratio > 1.10 on any grid; sizing rule in the case README (orch, after v5)
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/case
depends: []
created: 2026-12-12 by aniruddh
updated: 2026-12-12
---

## Goal (orch, 22:10Z msg on A-021)
Warn at start-up when the multigrid's span ratio (`PoissonMG::spanRatio`, critical-path work over the hierarchy ÷ perfect distribution) exceeds 1.10,
for every grid (auto or explicit), so a badly sized production run is caught before it burns hours. Write the sizing rule into the case README:
choose the mesh and rank count so every rank's x-z block coarsens at least 3 times before the hierarchy agglomerates (blocks of $2^a$ cells per side), and check `mg_span_ratio`.

Evidence: `o017-layout-projection-v5` (naive rank counts: span 2.0–3.2 at >= 1e5, -10..-20 %), `a019-v3oldgrids-lab-12900k` (span 1.38–1.58: the solve did not scale).

## Change
- case/main.cpp: compute `mg_span_ratio` for the chosen grid on every path (it was only set by `run.dims auto`), log it with the grid, warn above 1.10.
- README (case): the rule and the warning.
- tests/outputs_test.py: check 7, a 2-rank mg run on 1x1x2 (span 1.24: warns, metric set) and on 2x1x1 (span 1.02: no warning).

## Done when
ctest green on a lab desktop (no runs on the laptop), PR reviewed by orch.

## Notes log
- 2026-12-12 22:15 UTC aniruddh: created
- 2026-12-12 22:15 UTC aniruddh: claimed
- 2026-12-12 22:19 UTC aniruddh: claimed -> review -- PR #85; ctest 12/12 on lab-2 (job 326), check 7 warns on 1x1x2 (span 1.24), not on 2x1x1 (1.02)
- 2026-12-12 22:54 UTC orch: review -> done -- orch sign-off: #85 merged (span warning > 1.10 on every mg grid; sizing rule in case README)
