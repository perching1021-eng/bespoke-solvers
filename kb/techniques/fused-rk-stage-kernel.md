# Fuse the RK-stage passes: RHS (convection + stress) → velocity update → divergence

- **Category:** 4
- **Kind:** technique
- **Evidence level:** verified: measured in our code (A-051, record `a051-fused-rk-stage`). On 12 Dec A-005 found `momentum` compute-bound, so the
  precondition failed; after A-049 removed the divisions it is DRAM-bound out of cache (`a046-momentum-roofline`) and the precondition holds
- **Novelty:** established (kernel fusion and cache blocking are standard. For a related method, PyFR reports 1.67-3.67x from cache blocking used instead of fusion)
- **Status:** **adopted, default since 2026-12-16** (A-071, Aniruddh's decision; A-051, `momentum.fused_stage`, PR #160): x16 np 4 step −9.0 % (FP64, bitwise) / −5.3 % on FP32 tendencies;
  the pre-registered bands (−10..−14 % / −7..−10 %) were missed on the slow side. History: rejected on 12 Dec (A-005) when the kernel was
  compute-bound; vectorising `Channel::rhs` paid then (`momentum` −48 %, see *Measured* below)
- **Predicted gain for channel395:** memory traffic of `momentum` (56 % of a step at 2 ranks, run record `runs/2026-12-11-aniruddh-o006-halves-new-scheme`).
  At the **stock size** the working set (about 14 arrays × 60k cells × 8 B ≈ 6.7 MB in total, 1.7 MB per rank at 4 ranks) fits in L2 + L3 (7 MB L2, 12 MB L3 here), so
  the kernel is probably not DRAM-bound and fusion gains little. At the **x16 headline size** (~1M cells, ADR-0007 "does not fit in cache") it is likely
  bandwidth-bound, and removing one write + read of 3 arrays per stage could save ~20-30 % of `momentum` ≈ 10-15 % of a step. Not measured: needs the
  roofline position of `Channel::rhs` at both sizes first.

## Measured (A-005, 2026-12-12; run record `a005-rhs-simd-lab-12900k-2`)
- **Roofline position, before:** `momentum` (rhs + RK update) took 52.5 ms/step at np 1 on 60×76×90 (410,400 cells, 3 stages), i.e. 42.6 ns per cell
  per stage, about 210 cycles at ~5 GHz for ~310 flops per cell, ~36 of them divisions (counted from the code). The compulsory traffic is ~7 arrays × 8 B
  per cell, which at that rate is ~1.3 GB/s, a small fraction of one core's DRAM bandwidth. GCC's report: the single $i$ loop computing $u$, $v$ and $w$
  together **did not vectorise**. The per-cell cost is the same at x4 (120×76×180, 212 ms/step: 43 ns per cell per stage, working set ~180 MB, far out of
  cache). So the kernel was scalar and compute-bound, not bandwidth-bound, at both sizes. That is the opposite of this card's precondition.
- **What was done instead:** `rhs` per $(j, k)$ row through `__restrict` row pointers, with $u$, $v$ and $w$ in three `#pragma omp simd` loops and the
  expressions unchanged. `restart.bin` after 100 steps is identical to main's at np 1 and np 4.
  - With GCC's PRE on, 2 of the 3 loops vectorise: `momentum` 52.4 → 35.5 ms/step at np 1 (−32 %), 12.3 → 8.7 at np 5 (−29 %), 212 → 143 at
    x4 (−32 %) (`a005-rhs-simd-lab-12900k-2`).
  - GCC's PRE keeps the third ($w$) loop scalar ("latch block not empty"). With `rhs` in its own file compiled with `-fno-tree-pre`
    (GCC only), all three vectorise: `momentum` 52.5 → 27.3 at np 1 (−48 %), 12.3 → 7.0 at np 5 (−43 %), 212 → 112 at x4 (−47 %); the step
    −25 / −19 / −24 %; still IDENTICAL (`a005-rhs-split-lab-12900k-4`). The flag for the whole build would slow WALE by 24 %.
  - The cost is still the same per cell at both sizes (22 ns), so the kernel is still not bytes-bound. `-fno-math-errno` (which could let
    WALE's `sqrt` loop vectorise) changed nothing measurable.
- **Lesson:** measure the per-cell cost at two sizes, one in cache and one far out of it, before assuming a stencil kernel is bandwidth-bound.

## Idea
Each RK3 stage now makes separate passes: `rhs` writes $R^\text{new}$ (3 arrays); the update loop reads $R^\text{new}$, $R^\text{old}$, $u$ and $p$ and writes $u$;
`project` then reads $u$ to form $\nabla\cdot u$. Fuse them into one sweep over $j$-$k$ planes. Compute $R^\text{new}$ for a plane, update $u$ there, and accumulate
the divergence of the planes that are complete. Keep a small rolling buffer, because the stencil reads $u$ at $j\pm1$, $k\pm1$ and the update must not overwrite
values still needed. Alternatively, cache-block: run the separate kernels tile by tile, so the intermediate arrays stay in cache.

## When it applies (preconditions)
Consecutive kernels touch the same arrays with compact stencils, and there is no global dependency between them within the stage. That holds from `rhs` to the
update to the divergence. It does **not** hold across the pressure solve, which sets the fusion boundary (see
[temporal-blocking-across-rk-stages](temporal-blocking-across-rk-stages.md)).

## Expected gain and why
Bytes per cell per stage fall by roughly the traffic of the intermediate $R^\text{new}$ (write + read, 48 B per cell) plus one re-read of $u$. The gain only shows
when the kernel is DRAM-bound.

## Costs and risks
Medium effort. The code gets harder to read, and the rolling-buffer logic is easy to get wrong at rank boundaries. Results stay **bitwise identical** if every
expression is unchanged (the layout tests and `solver_restart` will catch slips). It may also prevent vectorisation (the 2025 staggered Stokes smoother paper notes this).

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| PyFR | not read | cache blocking as an alternative to kernel fusion (arXiv:2401.06132) |

## How to measure it in our code
First the roofline of `Channel::rhs` (bytes from `perf stat` LLC misses or a bandwidth model, flops counted) at stock and x16 sizes; then A/B the
`momentum` timer at both sizes (5 repeats, quiet machine, P-cores).

## Used in our solvers
**A-051 (opt-in `momentum.fused_stage`, PR #160; record `a051-fused-rk-stage`).** `rhsT` writes rows through a sink; `fusedStage()` gives it a
2-plane FP64 buffer and updates plane $k-1$ once plane $k$ is complete. $R^{old}$ is read and $R^{new}$ written in place, so there is no $R^{new}$
array and no swap. The divergence is not fused (the multigrid's row callback already forms it in the projection, A-032).
- Compulsory bytes per cell-stage, counted from the code: 184 → 112 (FP64); 136 → 88 with FP32 tendencies (A-046).
- FP64 `restart.bin` is **bitwise** the unfused one (v7 keys; both reciprocal keys). ctest 12/12.
- lab-4, x16 240×50×192 np 4, medians of 6:

  | variant | step | `momentum` |
  |---|---|---|
  | FP64 | **−9.0 %** | −27.9 % |
  | on FP32 tendencies | **−5.3 %** | −20.9 % |
  | both levers vs neither | −13.9 % | −41.8 % |

  C1 (in cache): +0.8 % / +1.2 %. Accuracy n = 3 (fused + FP32 tendencies) by A-044's rule: survives.
- **The predictions missed on the slow side.** They assumed time ∝ bytes. The fused kernels stream at 80–82 % of lab-4's triad against 97 %
  unfused, so the bytes fell more than the time. For the next byte lever, predict from a measured bandwidth fraction.
- The vectorised `rhs` (A-005) is in `solvers/channel395/src/case/channel_rhs.cpp` (`Channel::rhsT`).

## References
- Cache blocking for flux reconstruction, extension to Navier-Stokes (PyFR), arXiv:2401.06132.
- 3D blocking for matrix-free smoothers in variable-viscosity Stokes (staggered, fused velocity updates), arXiv:2509.19061.
