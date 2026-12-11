---
id: T-017
title: Validate bespoke v0 against DNS and OpenFOAM
status: claimed
owner: aniruddh
phase: 1e
module: cases/channel395/validate
depends: [T-016, T-004]
created: 2026-12-11 by bootstrap
updated: 2026-12-11
---

## Goal
Show the bespoke solver meets the accuracy bar from ADR-0003.

## Context / pointers
- Use compare.py; plots for U+, rms profiles, uv+.

## Definition of done
- [ ] docs/reports/v0-accuracy.md with error table side by side with OpenFOAM
- [ ] run records for the validation runs

## Notes log
- 2026-12-11 bootstrap: created
- 2026-12-11 14:02 UTC orch: Salvage: previous M4 run + independent re-run (Re_tau 390.9 / 387.7 vs 392.24). Needs O-006 outputs, half-window sigma, hold-out (O-001).
- 2026-12-11 19:04 UTC aniruddh: claimed
