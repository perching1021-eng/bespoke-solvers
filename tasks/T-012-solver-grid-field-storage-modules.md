---
id: T-012
title: Solver: grid + field storage modules
status: open
owner: 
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
