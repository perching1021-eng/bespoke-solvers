---
id: T-006
title: Survey: OpenFOAM internals used by channel395
status: dropped
owner: 
phase: 1b
module: kb/solvers/openfoam.md
depends: []
created: 2026-12-11 by bootstrap
updated: 2026-12-28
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
- 2026-12-14 10:45 UTC aniruddh: Claimed 10:46 UTC. Worktree results/wt-t006 (branch aniruddh/T-006-of-survey). Verifying kb/solvers/openfoam.md §4-6 against v2606 source (stages 1-3, read functions not files), restructuring to the template, <= 3 anti-pattern cards. Docs-only PR when done.
- 2026-12-14 10:53 UTC aniruddh: Parked 10:55 UTC before any edit: orch relayed 'still frozen: no new optimisation and no new cards; after the headline PR, /wrap'. Plan for whoever resumes: verify kb/solvers/openfoam.md §4-6 against v2606 (§10 stages 1-3, read functions not files), restructure to kb/solvers/TEMPLATE.md, <= 3 anti-pattern cards (LDU face-addressed SpMV, field-algebra temporaries, local DIC iteration growth) once cards are allowed.
- 2026-12-14 10:53 UTC aniruddh: released
- 2026-12-28 14:22 UTC orch: open -> dropped -- Not doing (Aniruddh, 28 Dec 2026): channel395 work is closed; the next case is counterflow2d. Can be reopened.
