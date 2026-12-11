# Fuse the RK-stage passes: RHS (convection + stress) → velocity update → divergence

- **Category:** 4
- **Kind:** technique
- **Evidence level:** claimed (papers, other methods)
- **Novelty:** established (kernel fusion and cache blocking are standard. For a related method, PyFR reports 1.67-3.67x from cache blocking used instead of fusion)
- **Status:** idea
- **Predicted gain for channel395:** memory traffic of `momentum` (56 % of a step at 2 ranks, run record `runs/2026-12-11-aniruddh-o006-halves-new-scheme`).
  At the **stock size** the working set (about 14 arrays × 60k cells × 8 B ≈ 6.7 MB in total, 1.7 MB per rank at 4 ranks) fits in L2 + L3 (7 MB L2, 12 MB L3 here), so
  the kernel is probably not DRAM-bound and fusion gains little. At the **x16 headline size** (~1M cells, ADR-0007 "does not fit in cache") it is likely
  bandwidth-bound, and removing one write + read of 3 arrays per stage could save ~20-30 % of `momentum` ≈ 10-15 % of a step. Not measured: needs the
  roofline position of `Channel::rhs` at both sizes first.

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
Not yet.

## References
- Cache blocking for flux reconstruction, extension to Navier-Stokes (PyFR), arXiv:2401.06132.
- 3D blocking for matrix-free smoothers in variable-viscosity Stokes (staggered, fused velocity updates), arXiv:2509.19061.
