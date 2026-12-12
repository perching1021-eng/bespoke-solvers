---
id: T-017
title: Validate bespoke v0 against DNS and OpenFOAM
status: done
owner: aniruddh
phase: 1e
module: cases/channel395/validate
depends: [T-016, T-004]
created: 2026-12-11 by bootstrap
updated: 2026-12-12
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
- 2026-12-11 19:04 UTC aniruddh: Validation runs queued (PID 928925, waits for the A-009 chain PID 926059): results/t017/run.sh, log results/t017/run.log. Stock 40x50x30 and 40x50x60, time.cfl=1.0 (A-007 binary results/build-a006), from developed t=4000 fields; stage 1 ~500 units discard, stage 2 stats 2000 units; 2 ranks x 6 threads. Plus the O-001 590 run (results/o001/s2). Report: docs/reports/v0-accuracy.md.
- 2026-12-11 19:06 UTC aniruddh: Correction: the T-017 chain started at once (wrong wait PID), so it runs alongside the 590 run; script PID 928929. Accuracy only, so harmless (slower). A-009 now waits for both.
- 2026-12-11 19:14 UTC aniruddh: Stock C=1.0 (results/t017/stock) reproduces a006-dt0-3 within 2 sigma (as a007-cfl1-0). 40x50x60 C=1.0 (results/t017/z2, mean dt 0.272): eps_U+ 0.0561+-0.0023 vs dt 0.2's 0.0647+-0.0009 (a008-z2-dt02), Re_tau 401.9 vs 405.4 -> OUTSIDE 2 sigma, so C=1.0 may not be converged on the likely scorecard mesh. Discriminating runs from the SAME t=4000 field (dt 0.2, dt 0.15, C 0.8): results/t017/z2conv.sh, PID 929871, log results/t017/z2conv.log.
- 2026-12-11 19:45 UTC aniruddh: claimed -> review -- PR #21 (docs-only, auto-merge after CI). 40x50x60 and 590 hold-out pass; stock fails w' only.
- 2026-12-12 02:06 UTC orch: review -> done -- orch review 2026-12-12: approved (see message 'All pending reviews done')
