---
id: T-016
title: Solver: SGS model, flow-rate forcing, statistics, I/O + restart
status: open
owner: 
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
