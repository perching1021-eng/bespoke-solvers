---
id: A-051
title: Experiment: fused RK stage (rhs + update by planes, momentum.fused_stage opt-in): x16 np 4 momentum -25..-35 %, step -7..-10 % predicted on top of FP32 tendencies
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/case
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-14
---

**Card:** `kb/techniques/fused-rk-stage-kernel.md` (rejected 12 Dec on A-005's evidence that `momentum` was compute-bound). Reopened: with A-049's key,
`momentum` is DRAM-bound at x16 np 4 (record `a046-momentum-roofline`), which is the card's precondition.

**One change (opt-in key `momentum.fused_stage`, default false; default path untouched):** one sweep per RK stage over $k$ planes. `rhs` writes plane $k$'s
rows into a 2-plane FP64 buffer; then the RK update of plane $k-1$ runs (its old values are no longer read: the stencil reaches $k \pm 1$ only, ghosts are
copies), reading $R^{old}$ and writing $R^{new}$ into the same array in place (no swap, no $R^{new}$ array). Same expressions, so FP64 should be bitwise.

**Bytes per cell-stage (compulsory, counted from the code):** FP64 unfused 184 → fused 112 (−39 %); with `momentum.tendency_fp32` 136 → 88 (−35 %).

**Pre-registered predictions** (lab-4, np 4, P-cores, ABBA × 3, v8 keys + both reciprocal keys):
- x16 240×50×192, FP32 tendencies on, unfused → fused: `momentum` −25..−35 %, step −7..−10 % (momentum share 0.287).
- x16, FP64 tendencies, unfused → fused: `momentum` −30..−39 %, step −10..−14 % (share 0.354).
- C1 40×50×48 (in cache): step within ±3 %.
- `restart.bin` after 40 steps, FP64: fused == unfused **bitwise** with and without `projection.reciprocal` (predicted IDENTICAL; a rounding-level
  difference from FMA contraction would be reported as a miss and judged by the accuracy runs instead).

**Accuracy:** fused + FP32 tendencies, n = 3 (C1 base, run.noise 0.30/0.29/0.31), A-044's rule. Fused FP64 needs none if bitwise.
**Adopt opt-in iff** x16 np 4 step gain ≥ 3 % over the unfused counterpart AND (bitwise OR accuracy survives). Else reject; recorded either way.

## Notes log
- 2026-12-13 19:02 UTC aniruddh: created
- 2026-12-13 19:02 UTC aniruddh: claimed
- 2026-12-13 19:05 UTC aniruddh: Implementation c80c439 on branch aniruddh/A-051-fused-rk-stage (= A-046 PR branch 9861106 + 1). Jobs queued (predictions above, unchanged): lab-4 440 = build -Werror + ctest (4 new test_m3 decomp fused runs) + restart.bin bitwise (default vs main 01e86a9; fused vs unfused FP64 with v7 keys and with both reciprocal keys) + timing b/bF/t/tF (b bF t tF tF t bF b x 3) at x16 and C1 np 4; accuracy 441 d1 / 442 lab-2 / 443 lab-4 (C1 base, both reciprocal keys + tf32 + fused, noise 0.30/0.29/0.31).
- 2026-12-13 19:28 UTC aniruddh: claimed -> review -- PR #160 (aniruddh/A-051-fused-rk-stage-pr; tree == c80c439). Record a051-fused-rk-stage: FP64 fused bitwise == unfused (3 pairs incl. default vs main); x16 np 4 step -9.0 % (FP64) / -5.3 % (on FP32 tendencies), momentum -27.9 / -20.9 %: all four x16 predictions MISSED on the slow side (fused kernels at 80-82 % of triad vs 97 % unfused); C1 +0.8/+1.2 % in band; accuracy n=3 (fused+tf32) SURVIVES. Adopted opt-in by the pre-registered rule.
- 2026-12-14 05:09 UTC orch: review -> done -- orch sign-off sweep 14 Dec: all PRs merged; outcome recorded
