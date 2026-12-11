---
id: O-005
title: Null test: score OpenFOAM against itself
status: claimed
owner: aniruddh
phase: 1e
module: bench/score.py
depends: [T-004, O-004]
created: 2026-12-11 by orch
updated: 2026-12-11
---

## Goal
A null test of the whole evaluation pipeline: score OpenFOAM against itself. The scorecard must say about 1.0× (within noise) and PASS on accuracy. Anything else means the harness, normalisation or gates are broken.

## Context / pointers
- Manifest template: `bench/eval/manifest.example.json`. Use OpenFOAM's records and profiles as both "ours" and "openfoam".
- Do it on both laptops, since this also exercises the replication gate.

## Definition of done
- [ ] the null-test scorecard is attached to this task's notes, and any bugs found are fixed

## Notes log
- 2026-12-11 13:16 UTC orch: created
- 2026-12-11 21:57 UTC aniruddh: claimed
