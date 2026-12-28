---
id: T-005
title: Profile the OpenFOAM baseline: where does the time go?
status: dropped
owner: 
phase: 1a
module: cases/channel395/openfoam
depends: [T-002, T-008]
created: 2026-12-11 by bootstrap
updated: 2026-12-28
---

## Goal
Per-phase timing breakdown of pimpleFoam on channel395 (momentum assembly/solve, pressure solve, SGS model, comms, I/O), plus strong scaling 1-2-4-8 ranks on the laptop.

## Context / pointers
- Tools: OpenFOAM's `profiling` switch in controlDict (openfoam.com), perf, `mpirun --report-bindings`.
- Follow docs/performance-methodology.md (pinning, repetitions, warm-up exclusion).
- Use bench/run_scaling.py --parser openfoam.

## Definition of done
- [ ] Run records for scaling sweep
- [ ] docs/reports/baseline-performance.md with breakdown + scaling plot + top-3 hypotheses for why it scales badly

## Notes log
- 2026-12-11 bootstrap: created
- 2026-12-11 14:02 UTC orch: Salvage: M5 tables (ms/step, efficiency, where time goes) in docs/reports/salvaged-2026-12-11.md; re-measure with run_scaling.py --mpicount (>=5 repeats).
- 2026-12-28 14:22 UTC orch: open -> dropped -- Not doing (Aniruddh, 28 Dec 2026): channel395 work is closed; the next case is counterflow2d. Can be reopened.
