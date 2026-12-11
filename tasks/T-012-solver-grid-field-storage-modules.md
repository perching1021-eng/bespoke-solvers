---
id: T-012
title: Solver: grid + field storage modules
status: review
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
