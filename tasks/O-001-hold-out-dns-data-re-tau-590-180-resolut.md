---
id: O-001
title: Hold-out DNS data (Re_tau 590, 180) + resolution policy in wall units
status: claimed
owner: aniruddh
phase: 1a
module: cases/channel395/reference
depends: [T-003]
created: 2026-12-11 by orch
updated: 2026-12-11
---

## Goal
Hold-out DNS data and a resolution policy stated in wall units, so that the 590/180 grids are *derived*, never tuned (ADR-0007 B3).

## Context / pointers
- `cases/channel395/reference/fetch_mkm.sh 590` and `... 180`. The URL pattern copies the 395 one and is UNVERIFIED. If it 404s, find the MKM files on the database site and fix the script.
- `compare.py --self-test-real --ref .../data-590 --re-target 590` must pass.
- Policy: target $\Delta x^+$, $\Delta z^+$, first-cell $y^+$, stretching law and domain size in units of $\delta$, written in `cases/channel395/README.md`. The 395 grid must follow from the same policy.

## Definition of done
- [ ] data-590 (and data-180 if available) committed with PROVENANCE
- [ ] resolution policy documented; grids for 180/395/590 listed
- [ ] `allowed_config_keys` in spec.json still sufficient (else a spec PR approved by both humans)

## Notes log
- 2026-12-11 13:16 UTC orch: created
- 2026-12-11 18:51 UTC aniruddh: claimed
