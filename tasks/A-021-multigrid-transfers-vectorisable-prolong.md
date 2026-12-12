---
id: A-021
title: Multigrid transfers vectorisable: prolongation by z-blended row + per-factor x phases, restriction along the row (from A-020's split: prolong 17-24 %, restrict 12 %)
status: done
owner: aniruddh
phase: pp1d
module: solvers/channel395/src/core
depends: [A-020]
created: 2026-12-12 by aniruddh
updated: 2026-12-12
---

## Goal
Lower the multigrid's $F$ by making the grid transfers vectorisable (card halo-only-multigrid-pressure; evidence `a020-mg-kernels-lab-12900k-2`).
- **Prolongation** is 17–24 % of the solve at 2 fixed V(2,1) cycles, about twice a residual pass. Its inner loop does not vectorise: an integer divide and modulo by the factor per element, and the weights computed in double per element.
- **Restriction** is 11–12 %. Its sums run over the factor (trip count 1–3) instead of along the row.

## The one change
- **Prolongation:** blend the two coarse rows in $z$ into one temporary row, then interpolate in $x$ with the factor as a compile-time constant (1, 2, 3; other factors keep a generic loop). The weights are the same; values change by round-off only.
- **Restriction:** accumulate along the row per $x$ phase, again specialised on the factor. Same summation order, so bitwise identical.

## Prediction (Amdahl on A-020's shares; FFT solve 27.3 / 8.13 ms/step)
- Prolongation falls to about one residual pass.
- Restriction falls by about 40 %.
- $F$ 1.32 → **~1.08** at np 1, 1.33 → **~1.20** at np 5 (60x76x90).

## Measurement
- Lab job: `-Werror` build, ctest.
- `-fopt-info-vec-optimized` report: do the new loops vectorise?
- Same runs as A-020 (job 323, timers on): n1, n5, n4 auto, 3 interleaved repeats, FFT in the same job.
- n5 without timers, for $F$ as quoted elsewhere.

## Accuracy
The test suite: FFT equality to 1e-11, convergence factor, layout independence to 1e-12, mixed precision. 2 fixed cycles differ from the previous build by round-off. A full-window run is needed only if the per-cycle factor changes.

## Adopted if
$F$ at np 5 falls beyond the repeat spread, with tests green. Otherwise rejected, with the record.

## Notes log
- 2026-12-12 21:52 UTC aniruddh: created
- 2026-12-12 21:52 UTC aniruddh: claimed
- 2026-12-12 21:54 UTC aniruddh: 2cbd544 on aniruddh/A-021-mg-transfers (stacked on A-020 #80). Lab-2 job 324 started 21:54Z: A/B vs build-a020 at np 5 and 1, timers split, vec reports, residual check.
- 2026-12-12 22:05 UTC aniruddh: claimed -> review -- PR open (includes #81). Record a021-mg-transfers-lab-12900k-2: F 0.99 (np 1), 1.09 (np 5); residual identical.
- 2026-12-12 22:09 UTC aniruddh: Projection v6 (record o017-layout-projection-v6): weak sized 1.19-1.22 flat (v5 1.13-1.16); strong +6 % in the compute-bound range. Timing series with the A-021 build: lab-4 161 running, d1 325 after 322.
- 2026-12-12 22:18 UTC aniruddh: PR #82 merged (b02603a) on orch's approval after main was merged in (diff-of-diffs 0). Card/shortlist/ledger: #84. v3 timing: d1 325 now builds main b02603a (solvers tree == 5ed565b, which lab-4 161 is timing).
- 2026-12-12 22:31 UTC orch: review -> done -- orch sign-off: #82 merged (vectorised transfers; F 1.30->1.09 at np 5, record a021-mg-transfers-lab-12900k-2); projection v6
