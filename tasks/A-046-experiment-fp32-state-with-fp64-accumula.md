---
id: A-046
title: Experiment: FP32 state with FP64 accumulation, step 1 = momentum roofline probe (cost per cell-step x1.25-1.4 predicted)
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

**Card:** [fp32-state-fp64-accumulation](kb/techniques/fp32-state-fp64-accumulation.md); shortlist "Desktop levers" row 3 (O-013).

**Predicted:** cost per cell-step ×1.25–1.4.
- `momentum` is 35 % of a v7 step and compute-bound (A-005), so FP32 doubles its SIMD lanes.
- `halo`, `sgs` and the projection's FP64 passes halve their bytes.
- The multigrid is already mixed precision.
- Probability 0.5. E ≈ 6.

**Step 1 (probe, no code):** a roofline of `momentum` on lab-4: flops and bytes per cell per step (counted from `channel_rhs.cpp`) against the achieved time per cell and the machine's measured bandwidth and peak.
- **Kill:** `momentum` is neither compute-bound nor bandwidth-bound at FP64, e.g. latency- or gather-bound, so that FP32 would gain < 15 % of its time.

**Step 2:** only if step 1 survives. Template `Field` and the momentum/SGS kernels on the scalar type, keep FP64 accumulators (bulk, statistics), opt-in. Then measure the timers and run the accuracy gates (rounding-level changes, so judged by the gates).

## Notes log
- 2026-12-13 15:15 UTC aniruddh: created
- 2026-12-13 18:33 UTC aniruddh: claimed
- 2026-12-13 18:35 UTC aniruddh: Step 1 SURVIVES (record a046-momentum-roofline): with momentum.reciprocal on, momentum is DRAM-bound at x16 np 4 (23.3 core-ns/cell-stage vs 7.6-8.0 in cache; implied 84-96 % of 32.9 GB/s triad at 162-184 B/cell-stage); key off it was division-bound (22-30 ns). This also explains the v8 candidate's x16 np 4 miss. Next slice (pre-registered in the record): FP32 RK tendencies only (R_new/R_old float): momentum -20..-26 % and step -7..-9 % at x16 np 4.
- 2026-12-13 18:43 UTC aniruddh: Slice 2 PRE-REGISTERED (before any run): branch aniruddh/A-046-fp32-tendencies 78a4d7d (on A-050 ffcbfbe), key momentum.tendency_fp32 (opt-in; R_new/R_old FP32, arithmetic FP64). Jobs: lab-4 436 = build -Werror + ctest (3 new test_m3 decomp tf32 runs) + restart.bin bitwise (default vs main 6dbc5ce; both keys vs ffcbfbe) + timing b (v8 keys + both reciprocal keys) vs f (b + tf32), order b f f b x 3, np 4 P-cores 0-3: x16 240x50x192 (300 steps) and C1 40x50x48 (1505). Predictions: x16 np 4 momentum -20..-26 %, step -7..-9 %; C1 np 4 step within +-3 % (in cache, no byte bound). Accuracy: 437 d1 / 438 lab-2 / 439 lab-4, C1-395b with all three keys, run.noise 0.30/0.29/0.31, A-044's rule (|mean shift| <= 2 sqrt(s^2/n + s^2/5) on U+, u'+, v'+, w'+, uv+, Re_tau vs R1-R5, plus B.1). Adopt opt-in iff x16 np 4 step gain >= 3 % AND accuracy survives n=3; else reject, recorded either way.
- 2026-12-13 18:58 UTC aniruddh: claimed -> review -- Slice 2 PR #158 (aniruddh/A-046-fp32-rk-tendencies 9861106; tree == 78a4d7d). Record a046-fp32-rk-tendencies: x16 np 4 step -9.0 %, momentum -26.3 % (fast edge of -7..-9 / -20..-26); C1 np 4 +1.1 % (in +-3 %); ctest 12/12; default bitwise main; accuracy n=3 SURVIVES (largest v'+ -0.0042/0.0081, B.1 3/3). Opt-in per the pre-registered rule.
- 2026-12-13 19:48 UTC orch: review -> done -- orch sign-off: step 1 + slice 2 (#158) merged opt-in; accuracy SURVIVES
