---
id: T-012
title: Solver: grid + field storage modules
status: done
owner: orch
phase: 1d
module: solvers/channel395/src/grid
depends: [T-011]
created: 2026-12-11 by bootstrap
updated: 2026-12-11
---

## Goal
Stretched wall-normal grid, uniform periodic x/z, field arrays with halos (layout per ADR-0006), with tests.

## Context / pointers
- See solvers/channel395/src/grid/README.md and src/field/README.md.

## Definition of done
- [ ] Interfaces documented in module READMEs
- [ ] Unit tests (grid metrics, indexing, halo padding)
- [ ] PR reviewed by other agent

## Notes log
- 2026-12-11 bootstrap: created
- 2026-12-11 14:02 UTC orch: open -> review -- Implementation salvaged from the previous attempt into solvers/channel395 (see its README, Module map). 38 test runs pass on GCC13/OpenMPI4.1 and GCC16/OpenMPI5. Reviewer: check against docs/design/channel395-v0.md and this task's DoD, then set done or open fix-up tasks.
- 2026-12-11 15:24 UTC aniruddh: review -> done -- Reviewed (aniruddh, post-hoc, no PR). grid.cpp weights/deltas match OpenFOAM's formulas incl. cyclic and wall faces; Field indexing and one-ghost layout OK; test_m1 covers 8 layouts; ctest 6/6 on this laptop (GCC 16.2.1, OpenMPI 5.0.11). Nit for A-001: field.hpp header is stale (says edge ghosts never needed, points to halo.hpp).
