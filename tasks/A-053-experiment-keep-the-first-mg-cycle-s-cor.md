---
id: A-053
title: Experiment: keep the first MG cycle's correction in FP32 (no FP64 phi = 0 + e1 pass; poisson.mg_e1_fp32, bitwise): x16 np 4 solve -7..-16 %, step -3..-7 % predicted
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/core
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-14
---

## Why (measured first)
lab-4 job 448 (`results/a053/split`, c80c439, the v8 keys + all four opt-in levers, `poisson.mg_timers`, np 4 P-cores, 3 repeats):
at x16 240x50x192 the multigrid solve is 41.7 ms per step, and its kernel split (shares of the solve, median of 3) is
other 0.405, smooth 0.321, residual 0.201, ghosts 0.040, prolong 0.030, restrict 0.003, coarse 0.001.
`kOther` is the driver's full-array passes in `PoissonMG::solve()`: the divergence row callback (A-032) with the FP64 rhs and
FP32 rhs copies, the zero fill of the FP32 correction per cycle, **`L.phi = 0 + e1` after the first fixed cycle**, the final
shift and copy, and one all-reduce. That is 16.9 ms per step (17 % of the step). At C1 it is 6 % of the solve, because the
level fits in cache there.

## The one change
At the operating point (mixed, zero guess, `tol` 0, exactly 2 fixed cycles, no warm start), keep the first cycle's
correction e1 in FP32 (a second FP32 level-0 buffer, swapped in, O(1)) instead of forming the FP64 phi = 0 + e1:
- the cycle-2 residual reads e1 (FP32 ghosts exchanged, 4 B) as 0.0 + double(e1), the same arithmetic as reading the FP64 phi;
- the final pass computes ((0 + double(e1)) + double(e2)) - shift, the same as now.
Results bitwise identical (the same operations on the same values). Key `poisson.mg_e1_fp32`, default on, false = as before
(for the bitwise test). Other configurations are unchanged.

## Prediction (x16 np 4, step median, timers off)
Bytes saved per level-0 cell per solve: the pass L.phi = 0 + e1 (read 4, write 8, write-allocate 8: 20 B), plus 4 B less
read in the cycle-2 residual and 4 B in the final pass: 20-28 B (of roughly 100 B in kOther + 24 B in that residual).
At 6.6-10 GB/s per rank (80 % of triad / the rate kOther implies) on 576k cells per rank: 1.2-2.4 ms per solve,
3.5-7.4 ms per step. Our byte predictions have missed on the slow side (A-046, A-051), so registered:
**solve -7..-16 %, step -3..-7 %** at x16 np 4; C1 within +-1 % (in cache). Halo bytes per step: one FP64 exchange per
solve becomes FP32 (small drop); exchange count unchanged.

## Measurement
lab-4, np 4 P-cores 0-3, OMP 1, ABBA x 3 (6 runs per arm), x16 300 + 5 steps and C1 1505 + 5, both arms on the same build,
all levers on, key on vs off. Bitwise check in the job: C1 restart fields on vs off byte-identical.

## Adopted / rejected
Adopted (default on) if the tests show bitwise identity (1 and 4 ranks, all MG modes the A-041 test covers) and the x16 step
median improves beyond the noise bands. Rejected if no step gain: then revert to the old path (the code stays only if it pays).
No accuracy runs: bitwise identical by construction and by test.

## Notes log
- 2026-12-13 19:55 UTC aniruddh: created
- 2026-12-13 19:56 UTC aniruddh: claimed
- 2026-12-13 19:59 UTC aniruddh: Branch aniruddh/A-053-mg-e1-fp32 96f2b99 (on main 52785b5): poisson.mg_e1_fp32 default on, bitwise by construction; test_mg 3k (16 mixed modes, two solves per solver, 1-8 ranks). lab-4 job 449 queued 19:59 UTC: build -Werror, full ctest, restart.bin bitwise (on vs main, off vs main, all levers on vs off), timing e o o e x 3 at x16 and C1. Basis: job 448 kernel split (results/a053/split).
- 2026-12-13 20:13 UTC aniruddh: claimed -> review -- adopted by rule: bitwise (ctest 12/12, test_mg 3k on 9 decomps, restart.bin IDENTICAL x4); x16 np 4 step -3.25 %, solve -7.6 % (bands -3..-7 / -7..-16, slow edge); C1 -0.3 % noise; record a053-mg-e1-fp32
- 2026-12-14 05:09 UTC orch: review -> done -- orch sign-off sweep 14 Dec: all PRs merged; outcome recorded
