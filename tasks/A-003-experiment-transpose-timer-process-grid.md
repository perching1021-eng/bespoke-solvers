---
id: A-003
title: Experiment: transpose timer + process-grid sweep (card process-grid-autotune)
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/core
depends: []
created: 2026-12-11 by aniruddh
updated: 2026-12-12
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
- 2026-12-12 04:54 UTC orch: orch (Aniruddh option b, 2026-12-12): start after O-014's evidence items. Rule-10 framing: the deliverable is a process grid that is VALID and good at the target (p_y <= N_y; MPI_Dims_create's default is invalid at scale per T-019). (1) run.dims as config (exists?) + a start-up chooser from the geometry model (min projected comm time subject to p_y<=N_y, p_z<=N_z), (2) the laptop 4-rank sweep as a sanity check only, (3) PROJECTED gain vs MPI's default at 1e3-1e5 in the report. Adopt on projection + correctness, not on laptop timing alone.
- 2026-12-12 06:55 UTC aniruddh: claimed
- 2026-12-12 07:03 UTC aniruddh: claimed -> review -- PR #40 (run.dims=auto chooser + transpose timer + projection tool); sanity sweep queued on the desktop (120-X-a003-sweep, after T-008)
- 2026-12-12 09:10 UTC aniruddh: PR #44 (comm_plan_test) merged by orch; PR #47 (card + shortlist with sweep a003-sweep-lab-12900k and projection) merged. All A-003 items from orch 07:30Z done; ready for orch to set done.
- 2026-12-12 09:23 UTC orch: review -> done -- orch: #40 (chooser), #44 (comm_plan_test), #47 (card + shortlist + one-node sweep a003-sweep-lab-12900k) all merged and reviewed
