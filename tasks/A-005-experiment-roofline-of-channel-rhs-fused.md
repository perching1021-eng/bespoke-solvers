---
id: A-005
title: Experiment: roofline of Channel::rhs + fused RK-stage kernel (card fused-rk-stage-kernel)
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/case
depends: []
created: 2026-12-11 by aniruddh
updated: 2026-12-13
---

## Goal
Experiment for card `kb/techniques/fused-rk-stage-kernel.md` (shortlist 2=): is `Channel::rhs` + RK update bandwidth-bound, and does fusing them pay?

## Steps
1. Roofline position of `Channel::rhs` and the update loop at stock (40x50x30) and x16 (160x50x120) sizes, 1 rank on a P-core: flops counted from the code,
   bytes from `perf stat` (LLC-load-misses x 64 B) or the triad bandwidth bound (bench/machines/aniruddh-laptop.md). Record as a run record.
2. Only if it is bandwidth-bound at x16: one change, fuse the update into the rhs sweep (rolling plane buffer), bitwise-identical results.
   A/B the `momentum` timer at both sizes, 1 and 4 ranks, 5 repeats, quiet machine.

## Predicted gain and basis
~20-30 % of `momentum` at x16 (one write+read of 3 arrays saved per stage); ~0 at stock size (working set fits in L2+L3). Confidence 0.25.

## Accuracy check
Bitwise identical: solver_restart, layout tests, solver_outputs; compare restart.bin of a 100-step run before/after with cmp.

## Adopted / rejected
Adopted if `momentum` at x16 improves by more than the spread with no regression at stock size; rejected (card updated) otherwise.

## Notes log
- 2026-12-11 17:03 UTC aniruddh: created
- 2026-12-12 22:40 UTC aniruddh: claimed
- 2026-12-12 22:43 UTC aniruddh: DECISION: step 1 (roofline) answered by measurement: Channel::rhs ~42.6 ns/cell/stage at np 1 on 60x76x90 (momentum 52.4 ms/step, a023 n1-B), ~213 cycles/cell for ~310 flops incl ~36 divisions: scalar, not bandwidth-bound. GCC report (lab-2 job 329): the rhs loop does not vectorise; WALE's does not either (sqrt with errno). So the one change is vectorisation, not fusion: 922b96d rewrites rhs per row (raw pointers, u/v/w in separate omp simd loops, same expressions). Lab-2 job 330: B (922b96d), C (B + -fno-math-errno), A (main channel.cpp); cmp of restart.bin, momentum A/B/C x3 at stock np 1/5 and x4 np 1.
- 2026-12-13 00:10 UTC aniruddh: claimed -> review -- PR #90: momentum -48 % (GCC scoped -fno-tree-pre), -32 % flag-free; IDENTICAL; records a005-rhs-split-lab-12900k-4, a005-rhs-simd-lab-12900k-2
- 2026-12-13 02:10 UTC orch: review -> done -- PR #90 merged (orch review); in scorecard v4
