---
id: T-017
title: Validate bespoke v0 against DNS and OpenFOAM
status: open
owner: 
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
