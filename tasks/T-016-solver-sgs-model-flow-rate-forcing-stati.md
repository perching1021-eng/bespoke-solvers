---
id: T-016
title: Solver: SGS model, flow-rate forcing, statistics, I/O + restart
status: done
owner: orch
phase: 1d
module: solvers/channel395/src/sgs
depends: [T-015]
created: 2026-12-11 by bootstrap
updated: 2026-12-11
---

## Goal
Everything needed to run channel395 to statistical steady state and output the profile CSV contract.

## Context / pointers
- Modules: src/sgs, src/forcing, src/stats, src/io. Statistics averaged over x, z, time and both channel halves.

## Definition of done
- [ ] Restart reproduces bitwise (same ranks)
- [ ] profile CSV written per contract

## Notes log
- 2026-12-11 bootstrap: created
- 2026-12-11 14:02 UTC orch: open -> review -- Implementation salvaged from the previous attempt into solvers/channel395 (see its README, Module map). 38 test runs pass on GCC13/OpenMPI4.1 and GCC16/OpenMPI5. Reviewer: check against docs/design/channel395-v0.md and this task's DoD, then set done or open fix-up tasks.
- 2026-12-11 15:24 UTC aniruddh: review -> blocked -- Reviewed (aniruddh). WALE matches OpenFOAM's k-form (incl. (Sd:Sd)^(5/4), 1e-15), gradient tensor indices and wall nu ghost OK; stats per-row sums + one MPI_Reduce OK. MUST-FIX: restart is NOT reproducible (DoD fails): diff 3e-3 in u after 10 steps, because p's ghosts are not exchanged after readFields and FFTW_MEASURE is nondeterministic; with both fixed it is bitwise equal at np 1 and 4 (verified in a scratch copy). Fix: A-001. Profile CSV contract not written yet: O-006. Blocked on A-001 and O-006.
- 2026-12-11 15:40 UTC aniruddh: Restart item fixed by A-001 (PR #2): bitwise at np 1 and 4 (ctest solver_restart). Still blocked on O-006 (profile CSV contract).
- 2026-12-11 17:11 UTC aniruddh: blocked -> done -- orch asked (msg 20261211T165930Z): done once PR #6 merged; merged 17:09 UTC
