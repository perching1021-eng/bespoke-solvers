---
id: T-008
title: Machine characterization: bandwidth, topology, pinning, noise
status: claimed
owner: aniruddh
phase: 1a
module: bench/machines
depends: [T-001]
created: 2026-12-11 by bootstrap
updated: 2026-12-12
---

## Goal
Know the ceilings of each laptop so we can say how close to peak we are (roofline) and get reproducible timings on a hybrid P/E-core CPU.

## Context / pointers
- `build/ch395 --mode triad` is a STREAM-triad (MPI+OpenMP) for memory bandwidth.
- lscpu / lstopo for topology; identify P-cores vs E-cores; choose a pinning recipe.
- Measure run-to-run noise (10 repeats) -> sets how many repeats we need.

## Definition of done
- [ ] machine file has: bandwidth vs ranks/threads table, pinning recipe, noise %
- [ ] Roofline primer section in docs/performance-methodology.md checked against real numbers

## Notes log
- 2026-12-11 bootstrap: created
- 2026-12-11 14:02 UTC orch: Salvage: bandwidth table, CPU topology and P-core pinning recipe are in bench/machines/aniruddh-laptop.md. Remaining: run-to-run noise, partner's machine.
- 2026-12-12 02:00 UTC aniruddh: claimed
