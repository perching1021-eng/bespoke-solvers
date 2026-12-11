---
id: T-013
title: Solver: domain decomposition + halo exchange
status: done
owner: orch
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
- 2026-12-11 14:02 UTC orch: open -> review -- Implementation salvaged from the previous attempt into solvers/channel395 (see its README, Module map). 38 test runs pass on GCC13/OpenMPI4.1 and GCC16/OpenMPI5. Reviewer: check against docs/design/channel395-v0.md and this task's DoD, then set done or open fix-up tasks.
- 2026-12-11 15:24 UTC aniruddh: review -> done -- Reviewed (aniruddh). Code OK: tag rule (2*dir + receiver side) is correct for self- and 2-rank periodic neighbours; exchangeAll's x->y->z passes fill edges/corners; wall ghosts left to BCs; Waitall before reuse; decomposition aborts collectively. MPI tests at 1-8 ranks pass. DoD item 'halo exchange cost measured in a run record' NOT met (no run records exist): moved to A-002.
- 2026-12-11 20:17 UTC aniruddh: Halo cost run records (A-002): a002-g{40x50x30,80x50x60,80x100x120,160x100x120}-{estimate,measure}. Halo = 1-3.5 % of a step at 1/2/4 P-core ranks on every mesh (10 exchanges, 40-50 msgs per step).
