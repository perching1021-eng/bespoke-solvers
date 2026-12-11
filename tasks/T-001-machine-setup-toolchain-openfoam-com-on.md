---
id: T-001
title: Machine setup: toolchain + openfoam.com on each laptop
status: claimed
owner: aniruddh
phase: 1a
module: bench/machines
depends: []
created: 2026-12-11 by bootstrap
updated: 2026-12-11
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
