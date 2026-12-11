---
id: T-016
title: Solver: SGS model, flow-rate forcing, statistics, I/O + restart
status: review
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
