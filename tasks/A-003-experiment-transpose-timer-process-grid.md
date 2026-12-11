---
id: A-003
title: Experiment: transpose timer + process-grid sweep (card process-grid-autotune)
status: open
owner: 
phase: 1d
module: solvers/channel395/src/core
depends: []
created: 2026-12-11 by aniruddh
updated: 2026-12-11
---

## Goal
Experiment for card `kb/techniques/process-grid-autotune.md` (shortlist rank 2), plus the instrumentation the whole transposes family needs.

## The one change
1. Add a `transpose` timer (methodology §7 name) around `Redistribution::run/runBack` (inside `poisson`), so the transpose share of the pressure solve is measured.
   Report it in run.json like the others.
2. Then sweep the process grid: `--set run.dims=PY,PZ` over every factorisation at 4 ranks (1x4, 2x2, 4x1) on 60k cells and on a 4x-replicated mesh (x4: 160x50x60?
   use make_grid.py --nx/--nz), 5 repeats each, `bench/run_scaling.py --parser runjson` (quiet machine, P-cores, check --report-bindings).

## Predicted gain and basis
0-20 % of a step at fixed rank count (unknown; MPI_Dims_create ignores the 50 x 30 y-z shape). Confidence 0.25.

## Accuracy check
None needed beyond ctest (layouts agree to round-off; solver_m4/solver_outputs).

## Adopted / rejected
Adopted if the best grid beats the default by more than the run-to-run spread (methodology §2) at either size: then make it the default (or autotune at start-up).
Record the transpose share in kb/shortlist.md and re-rank the transposes family.

## Notes log
- 2026-12-11 16:58 UTC aniruddh: created
