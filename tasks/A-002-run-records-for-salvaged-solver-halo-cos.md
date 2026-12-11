---
id: A-002
title: Run records for salvaged solver: halo cost (T-013) and Poisson timing vs N (T-014)
status: open
owner: 
phase: 1d
module: bench
depends: [A-001]
created: 2026-12-11 by aniruddh
updated: 2026-12-11
---

## Goal
Turn the salvaged solver measurements that T-013 and T-014 require into run records. Today the numbers exist only in
`docs/reports/salvaged-2026-12-11.md` and `archive/`, and `collab.py run list` is empty.

## What to record (`bench/run_scaling.py --record` or `collab.py run add`)
- T-013: halo-exchange cost per step (the solver's `halo` timer plus `core::stats` message and byte counts) at 1, 2 and 4 P-core ranks.
- T-014: pressure-solve time vs N (`test_m2` timing, or the `solve` timer) for at least 3 mesh sizes, at 1 and 4 ranks.

## Context
- Methodology: `docs/performance-methodology.md` §2 (5 repeats, median and spread, pinning per `bench/machines/aniruddh-laptop.md`).
- Machine must be quiet (`/proc/loadavg` < 1.0, PROMPT hard limit). Ask Aniruddh for the `performance` governor.
- Do this after A-001 if A-001 changes the FFTW planning flag (it changes Poisson timing).

## Definition of done
- [ ] run record(s) for halo cost (T-013) and Poisson timing vs N (T-014), linked from those tasks

## Notes log
- 2026-12-11 15:23 UTC aniruddh: created
