---
id: T-015
title: Solver: momentum, time integration, projection
status: open
owner: 
phase: 1d
module: solvers/channel395/src/timestep
depends: [T-014]
created: 2026-12-11 by bootstrap
updated: 2026-12-11
---

## Goal
Advance velocity with the chosen scheme and project to divergence-free.

## Context / pointers
- Verification ladder: steady laminar Poiseuille (exact), decaying Taylor-Green-like periodic test, divergence to round-off.

## Definition of done
- [ ] verification tests pass
- [ ] divergence ~ machine precision
- [ ] temporal order of accuracy measured

## Notes log
- 2026-12-11 bootstrap: created
