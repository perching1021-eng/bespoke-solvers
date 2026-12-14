---
id: T-006
title: Survey: OpenFOAM internals used by channel395
status: claimed
owner: aniruddh
phase: 1b
module: kb/solvers/openfoam.md
depends: []
created: 2026-12-11 by bootstrap
updated: 2026-12-14
---

## Goal
Understand exactly what OpenFOAM does per time step for this case and why it is slow/unscalable, as code-reading notes with file pointers.

## Context / pointers
- Key areas: fvMatrix/lduMatrix (LDU storage, owner/neighbour addressing), PISO/PIMPLE loop in pimpleFoam, GAMG + PCG/DIC, processor patches (halo), Allreduce in linear solvers, LES model (check which one channel395 uses), meanVelocityForce.
- Use kb/solvers/TEMPLATE.md; extract each reusable trick or anti-pattern into kb/techniques/.

## Definition of done
- [ ] kb/solvers/openfoam.md complete
- [ ] >= 5 technique cards (including anti-patterns) in kb/techniques/

## Notes log
- 2026-12-11 bootstrap: created
- 2026-12-11 14:02 UTC orch: Salvage: kb/solvers/openfoam.md = previous attempt's per-step formulas from v2606 source + measured MPI counts + source map. Remaining: re-verify key items, technique cards.
- 2026-12-14 10:45 UTC aniruddh: claimed
