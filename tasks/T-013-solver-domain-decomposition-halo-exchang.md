---
id: T-013
title: Solver: domain decomposition + halo exchange
status: open
owner: 
phase: 1d
module: solvers/channel395/src/decomp
depends: [T-011]
created: 2026-12-11 by bootstrap
updated: 2026-12-11
---

## Goal
MPI decomposition (slab or pencil per ADR-0006) and halo exchange, tested at 1/2/4 ranks.

## Context / pointers
- Design for overlap (non-blocking) from day one; measure exchange cost with timers.

## Definition of done
- [ ] MPI tests in ctest (mpiexec -n 2 and 4)
- [ ] halo exchange cost measured in a run record

## Notes log
- 2026-12-11 bootstrap: created
