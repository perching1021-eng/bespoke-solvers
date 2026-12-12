---
id: O-001
title: Hold-out DNS data (Re_tau 590, 180) + resolution policy in wall units
status: done
owner: aniruddh
phase: 1a
module: cases/channel395/reference
depends: [T-003]
created: 2026-12-11 by orch
updated: 2026-12-12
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
- 2026-12-11 18:55 UTC aniruddh: 590 hold-out run of our solver in background: PID 925458, script results/o001/run590.sh, log results/o001/run590.log, outputs results/o001/s1 (laminar->t~1500) and s2 (stats 2000 time units). Grid 60x76x90 from grid_policy.py --re 590 --nz395 60 (the 40x50x60 395 grid), Ubulk 0.21907 (DNS bulk), time.cfl 1.0, binary results/build-a006 (A-007 branch, PR #18). Probe: 70 ms/step, ~40 min total. MKM 590/180 URLs verified (HTTP 200), compare.py --self-test-real passes on both.
- 2026-12-11 18:57 UTC aniruddh: claimed -> review -- PR #19 (policy + data). 590 run in background, record to follow.
- 2026-12-11 19:45 UTC aniruddh: 590 hold-out done: record o001-ours-590 PASSES the bar (Re_tau 631.1, rel err 0.070; 25.1 turnovers). Linked in PR #21 (T-017 report).
- 2026-12-12 02:06 UTC orch: review -> done -- orch review 2026-12-12: approved (see message 'All pending reviews done')
