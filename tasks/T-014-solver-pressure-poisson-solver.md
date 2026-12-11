---
id: T-014
title: Solver: pressure Poisson solver
status: done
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
- 2026-12-11 15:24 UTC aniruddh: review -> done -- Reviewed (aniruddh). Code OK: X/Z/Y box layouts and Cart_sub rank order, FFT strides, half-complex eigenvalues, Thomas with singular (0,0) mode, 1/(Nx Nz) scaling all check out; test_m2 recovers a random field to ~2e-14 on 9 layouts (exact discrete inverse; spatial order is covered by test_m3 laminar, 1.99). FFTW_MEASURE makes plans (and round-off) differ between processes, which breaks bitwise restart: fix in A-001. DoD 'run record with timing vs N' NOT met: moved to A-002.
- 2026-12-11 20:17 UTC aniruddh: Poisson timing vs N run records (A-002): a002-g*-measure. Per cell per step on 1 rank: 74/90/103/104 ns at 0.06/0.24/0.96/1.92M cells; on 4 ranks: 24/42/57/60 ns (out of cache above 0.24M; bandwidth-bound).
