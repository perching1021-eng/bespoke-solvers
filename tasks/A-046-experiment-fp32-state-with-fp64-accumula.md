---
id: A-046
title: Experiment: FP32 state with FP64 accumulation, step 1 = momentum roofline probe (cost per cell-step x1.25-1.4 predicted)
status: claimed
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
