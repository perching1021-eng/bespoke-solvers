---
id: T-001
title: Machine setup: toolchain + openfoam.com on each laptop
status: dropped
owner: 
phase: 1a
module: bench/machines
depends: []
created: 2026-12-11 by bootstrap
updated: 2026-12-28
---

## Goal
Both machines can build the solver skeleton and run OpenFOAM (openfoam.com v2xxx). This task is shared: each agent ticks their own line.

## Context / pointers
- Setup steps: README.md (Quickstart) and docs/coding-standards.md (toolchain).
- Record OpenFOAM version (`foamVersion` or `$WM_PROJECT_VERSION`), compiler, MPI vendor/version.
- Fill bench/machines/<agent>-<machine>.md from bench/machines/TEMPLATE.md.

## Definition of done
- [x] aniruddh: `cmake` build + `ctest` pass; OpenFOAM tutorial runs; machine file committed (PR #1)
- [ ] partner: same
- [ ] Both machine files merged to main

## Notes log
- 2026-12-11 bootstrap: created
- 2026-12-11 15:09 UTC aniruddh: claimed
- 2026-12-11 15:11 UTC aniruddh: aniruddh line done: as user bespoke, Release build + ctest 6/6 pass, icoFoam/cavity runs, OpenFOAM v2606 Opt at /home/bespoke/OpenFOAM/OpenFOAM-v2606 (FOAM_BASHRC exported in ~/.bashrc). Machine file updated and merged in PR #1 (docs-only, author-merged after green CI). Partner line still open.
- 2026-12-11 15:11 UTC aniruddh: released
- 2026-12-11 17:21 UTC orch: orch: the partner's laptop is the 2nd machine for ADR-0007 replication (sprint O-014). OpenFOAM must be v2606 (same as the baseline), plus the same toolchain; then T-008, then T-018 replication runs.
- 2026-12-12 05:46 UTC orch: orch 2026-12-12: lab desktop (lab-12900k) is now the main machine; replication = laptop vs desktop. Partner's machine optional (adds cross-architecture evidence later).
- 2026-12-28 14:22 UTC orch: open -> dropped -- Not doing (Aniruddh, 28 Dec 2026): channel395 work is closed; the next case is counterflow2d. Can be reopened.
