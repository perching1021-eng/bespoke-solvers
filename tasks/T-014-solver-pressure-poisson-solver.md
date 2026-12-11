---
id: T-014
title: Solver: pressure Poisson solver
status: review
owner: orch
phase: 1d
module: solvers/channel395/src/poisson
depends: [T-012, T-013]
created: 2026-12-11 by bootstrap
updated: 2026-12-11
---

## Goal
Fast Poisson solve for the chosen discretization (e.g. FFT in x,z + tridiagonal in y), verified with a manufactured solution.

## Context / pointers
- Expected-order convergence test; timing vs grid size; compare with OpenFOAM's pressure-solve share from T-005.

## Definition of done
- [ ] MMS convergence test passes at expected order
- [ ] run record with timing vs N

## Notes log
- 2026-12-11 bootstrap: created
- 2026-12-11 14:02 UTC orch: open -> review -- Implementation salvaged from the previous attempt into solvers/channel395 (see its README, Module map). 38 test runs pass on GCC13/OpenMPI4.1 and GCC16/OpenMPI5. Reviewer: check against docs/design/channel395-v0.md and this task's DoD, then set done or open fix-up tasks.
