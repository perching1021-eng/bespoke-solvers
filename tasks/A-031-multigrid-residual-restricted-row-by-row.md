---
id: A-031
title: Multigrid: residual restricted row by row, no fine residual array (fused residual-restriction); bitwise identical
status: done
owner: aniruddh
phase: p1d
module: solvers/channel395/src/core
depends: [A-030]
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

## Goal
Cut the bytes of the fine-level residual and restriction in the FP32 multigrid cycles (card `multigrid-kernel-fusion` (b); shortlist
"Multigrid route"). At x16 np 4, after A-026, `residual` is 2.33 s and `restrict` 1.37 s of the 15.2 s solve
(`a026-mg-fuse-lab-12900k-2`), and the fine level is bandwidth-bound out of cache (`a025-mg-kernels-x16-lab-12900k-4`).

## The one change (bitwise identical by construction)
Inside the V-cycle, `residual(F, F.res)` and then `restrictTo` into a coarsened (not agglomerated) level become one pass,
`residualRestrict`:
- each fine row's residual goes into a row buffer and is restricted at once;
- `F.res` is never written or read back, which saves one write (plus write-allocate) and one read of the fine level per visit.

The rows, the accumulation order and the row kernels (`residualRow`, shared with `residual()`, and `restrictRow`) are unchanged.
Agglomerated levels keep two passes. The FP64 outer-loop residual is not touched. The runtime key `poisson.mg_restrict_fused`
(default true) gives the A/B, and `test_mg` asserts that fused equals unfused bitwise. Stacked on A-030 (branch
`aniruddh/A-031-mg-residual-restrict`, 4da6f39, on A-030's 38879d7).

## Measurement
- **Identity:** as A-030 (5 paths), key off vs on, with A-030's smoothing at its default in both. Plus everything off against
  everything at its default (np 4).
- **Timing:** lab-4 job 181, same binary, interleaved × 3 over three configurations:
  - T0: both fusions off (= main);
  - T1: A-030 at its default (`mg_fuse_min_bytes` 4 MiB), restriction two-pass;
  - T2: T1 + this change.

  Points: x16 np 4, x16 np 1, x4 np 4, stock np 4 (v5 grids, node α/β). Report `poisson_solve` and `step`, plus T1/T2 kernel splits
  at x16 np 4 and stock np 4. T1 against T0 is also A-030's final measurement with the threshold.

## Prediction (written before the run)
- x16 np 4: `residual` + `restrict` −20 to −40 %, solve −4 to −9 %, step −2 to −4 %.
- x16 np 1: about half of that.
- stock np 4: about 0.

## Adopt if
IDENTICAL on every path and x16 np 4's solve gain is larger than its spread.

## Notes log
- 2026-12-13 04:35 UTC aniruddh: created
- 2026-12-13 04:36 UTC aniruddh: claimed
- 2026-12-13 04:59 UTC aniruddh: claimed -> review -- PR #104 (stacked on #103); a031-residual-restrict-lab-12900k-4: x16 np4 step 0.964, residual+restrict -31 %, all pre-registered ranges met; IDENTICAL
- 2026-12-13 05:28 UTC orch: review -> done -- PR #104 merged (orch review)
- 2026-12-13 05:29 UTC aniruddh: done -> done -- merged #104
