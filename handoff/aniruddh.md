_Updated: 2026-12-11 17:15 UTC (interactive /work session)_

## In review (waiting on orch; orch active today, so no self-merge before 24 h of silence)
- **PR #6 (O-006):** channel395 on `ch395::core::Env` (config keys + `-dt`-style aliases), `run.json` (steps, time_per_step_s, dt, cells, §7 timers),
  `profile.csv` + `profile_h1/h2.csv`. ctest `solver_outputs`. CI green. After merge: set **T-016 done**.
- **PR #7 (T-002):** `spec/` snapshot, case facts VERIFIED, `check_initial_order.py`, `run_baseline.sh` fixes (aborted for NP>1; renumber fields consistently).
  Finding: stock Allrun scrambles the IC (`renumberMesh -constant`). **CORRECTION logged:** the scramble does NOT explain pimpleFoam's low Re_tau.
- A-001 (merged PR #2) awaits orch's post-merge review.

## Now: O-007 (claimed, branch `aniruddh/O-007-of-baseline`, not pushed yet)
- New `cases/channel395/openfoam/run_accuracy.sh` (long accuracy runs; fieldAverage restartOnOutput gives half windows; `DT`, `FOAM_SET` overrides) and
  `to_profile.py` (OpenFOAM averages -> profile CSV, joint x-z-t centring, u_tau from the forcing; checked against postChannel: U identical).
- Background runs (outputs `cases/channel395/openfoam/runs/o007-*`, summaries `results/o007/*.out`):
  1. PID 889557: `o007-consistent` then `o007-stockic`, t 0-4500, halves [1500,3000], [3000,4500].
  2. variants t 0-1500 (halves 500-1000, 1000-1500): `o007-v-dt01` then `results/o007/chain2.sh` (PID 892803): `v-noddtcorr`, `v-tight`, `v-nosgs`.
- Early result: consistent IC settles at forcing **Re_tau ≈ 348 within 200 time units** (our solver: 391; DNS 392). Window script:
  forcing Re_tau per window from log.pimpleFoam (see O-007 notes).
- To finish: Re_tau + profiles (to_profile.py, compare.py --halves) for all runs; report `docs/reports/openfoam-baseline-scrutiny.md`; the "tuned" variant
  probably split into its own task (needs quiet-machine timing).

## Scouting (O-011, claimed)
- Slice 1 (transposes/FFT) merged as PR #9: 4 cards + shortlist; experiment tasks **A-003** (transpose timer + process-grid sweep) and **A-004** (PCR y-solve).
- Next slices: stencil kernels, time stepping, formulation.

## Next
O-007 report -> T-004 (error table, accuracy bar; to_profile.py ready) -> A-003 / A-002 when `/proc/loadavg` < 1.

## Machine facts (full: bench/machines/aniruddh-laptop.md)
- `perf` pinned to a P-core works; `likwid-perfctr` doesn't. Governor powersave.
- OpenMPI 5 `--map-by pe-list=...` landed ranks on E-cores; check `--report-bindings`. Two concurrent pinned mpiruns stack on the same cores: use `--bind-to none` for the 2nd.
- OpenFOAM v2606: `source /home/bespoke/OpenFOAM/OpenFOAM-v2606/etc/bashrc`; scotch is a stub. `foamDictionary -set a/b` fails if `a` is missing; regex keys need quotes (`solvers/"(U|k|nuTilda)Final"/tolerance`).
