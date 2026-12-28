---
id: A-004
title: Experiment: distributed PCR wall-normal solve instead of y-transposes (card distributed-tridiagonal-pcr)
status: dropped
owner: 
phase: 1d
module: solvers/channel395/src/core
depends: [A-003]
created: 2026-12-11 by aniruddh
updated: 2026-12-28
---

## Goal
Experiment for card `kb/techniques/distributed-tridiagonal-pcr.md` (shortlist rank 1): solve the wall-normal tridiagonal systems of the pressure solve
distributed in y (local reduction + PCR across P_y + back-substitution) instead of transposing to y-pencils.

## The one change
A second code path in `core::PoissonFFT` that keeps y distributed for the tridiagonal step (2 of the 4 all-to-alls per solve disappear), selectable by config.

## Predicted gain and basis
About 2x on the Poisson solve at scale (claimed, Diez Sanhueza, Peeters & Costa 2025, CPC 316:109811, 2D decompositions); small on the laptop.
Measure: `poisson`/`transpose` timers and `--mpicount` all-to-all bytes at 4 ranks, then `bench/model/project.py` to 10^3-10^5 ranks before/after.

## Accuracy check
test_m2-style manufactured solution: agrees with the Thomas path to round-off on all layouts; ctest; restart bitwise per path.

## Adopted / rejected
Adopted if the projected step time at 10^4 ranks improves by more than the model's uncertainty and the laptop time does not regress by more than the spread.
Depends on A-003 (transpose timer). Do after T-011 (ADR-0006) confirms the FFT/pencil design.

## Notes log
- 2026-12-11 16:58 UTC aniruddh: created
- 2026-12-14 04:17 UTC aniruddh: open -> blocked -- frozen by Aniruddh 14 Dec; resume only on his word (orch 04:09 UTC). A-057: lab-4 timing job 479 stopped at 04:18 UTC, rc 143, no result; #173 stays a draft.
- 2026-12-28 14:21 UTC orch: blocked -> dropped -- Not doing (Aniruddh, 28 Dec 2026): channel395 work is closed; the next case is counterflow2d. Can be reopened.
