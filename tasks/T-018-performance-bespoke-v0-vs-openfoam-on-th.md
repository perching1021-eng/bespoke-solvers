---
id: T-018
title: Performance: bespoke v0 vs OpenFOAM on the laptops
status: claimed
owner: aniruddh
phase: 1e
module: bench
depends: [T-017, T-005]
created: 2026-12-11 by bootstrap
updated: 2026-12-11
---

## Goal
Measure the speedup honestly: cost to reach the same simulated time at matched accuracy, plus strong and weak scaling 1-8 ranks.

## Context / pointers
- Metrics and rules: docs/performance-methodology.md and ADR-0005.

## Definition of done
- [ ] docs/reports/v0-performance.md
- [ ] all numbers traceable to run records

## Notes log
- 2026-12-11 bootstrap: created
- 2026-12-11 14:02 UTC orch: Salvage: previous M5 (5-11x per step, best of 2 repeats, one laptop). Needs ADR-0007 gates: >=5 repeats, both laptops, headline size x16.
- 2026-12-11 20:00 UTC aniruddh: claimed
