---
id: T-015
title: Solver: momentum, time integration, projection
status: done
owner: orch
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
- 2026-12-11 14:02 UTC orch: open -> review -- Implementation salvaged from the previous attempt into solvers/channel395 (see its README, Module map). 38 test runs pass on GCC13/OpenMPI4.1 and GCC16/OpenMPI5. Reviewer: check against docs/design/channel395-v0.md and this task's DoD, then set done or open fix-up tasks.
- 2026-12-11 15:24 UTC aniruddh: review -> blocked -- Reviewed (aniruddh). Operators, wall mirrors, RK3 coefficients, incremental projection and flow-rate shift match design §2-4; div ~1e-13. MUST-FIX: convection is not energy-conserving on the graded y mesh (energy error independent of dt: +1.9e-2 relative at the case grading 10.7). ctest only ran the inviscid test on a uniform grid. A symmetry-preserving interpolation fix is verified in a scratch copy (ratio 7.99). Details + fix: A-001. Temporal order is measured only through the energy error (ratio 8 => 3rd order); design §8's Taylor-Green test does not exist. Blocked on A-001.
- 2026-12-11 15:40 UTC aniruddh: blocked -> done -- Unblocked by A-001 (PR #2): convection now conserves energy on the graded y grid (m3-inv-g-1/4 in ctest). DoD: verification tests pass; div ~1e-13; temporal order measured via the inviscid energy error (ratio 8 under dt/2 => 3rd order, uniform and graded). Not done: design §8's Taylor-Green decay test (would give the velocity's temporal/spatial order directly); worth adding when someone touches test_m3.
