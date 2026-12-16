# FP32 fields and kernels with FP64 accumulation where it matters

- **Category:** 4, 5
- **Kind:** technique
- **Evidence level:** claimed (papers, including incompressible channel flow at $Re_\tau = 550$); the RK-tendency slice verified in our code (A-046)
- **Novelty:** recent (systematic studies 2024–2025: Karp et al.; Siklósi et al.). Planned in the project notes as idea "3b" (FP32
  instead of FP64), this card adds the literature and the safeguards.
- **Status:** slice 2 measured (A-046): the FP32 RK tendencies (the SPDP-like variant) **pass** their bar; key **default since 2026-12-16** (A-071, Aniruddh's decision; `=false` restores FP64 tendencies), before that opt-in key
  `momentum.tendency_fp32` (merged #158). The full FP32 state is not tried.
- **Predicted gain for channel395:** bytes everywhere: memory traffic of the bandwidth-bound kernels and all-to-all volume both halve,
  SIMD width doubles. Up to about 2x in the weak-scaling regime; $G \approx 0.3$ at $p = 10^3$–$10^4$ (estimate, basis below). About zero
  where the step is all-to-all latency (stock mesh strong-scaled). Testable on the laptop.

## Idea
Store the velocity, pressure and work fields in FP32 and run the stencil kernels, FFTs and Thomas solves in FP32. Keep in FP64 only the
places where FP32 is known to fail:
- the simulation time $t$ and anything accumulated over many steps (running statistics; Karp et al. saw stagnation with frequent
  sampling);
- global sums and dot products (bulk velocity for the flow-rate forcing, CFL max is fine in FP32): FP64 or compensated (Kahan)
  accumulation of FP32 values;
- grid metrics computed once ($\Delta y_j$, interpolation weights, the tridiagonal coefficients): computed in FP64, then rounded once;
- optionally, the pressure: an FP32 FFT/Thomas solve inside one or two steps of iterative refinement, $r = f - A p$ in FP64,
  $p \leftarrow p + A_{32}^{-1} r$, if the divergence or the pressure statistics turn out sensitive.

The state could also be kept as FP64 with FP32 *increments* (the RK registers in FP32), which Siklósi et al. call the single-double
(SPDP) variant: it gains less (they report 1.39x vs 1.81x for full FP32 on an A100) but is safer.

## When it applies (preconditions)
- The code is memory-bandwidth-bound per node (stated for channel395) or bandwidth-bound in the transposes (weak scaling). On the target
  CPUs (AVX-512, SVE) FP32 also doubles the lanes, but the bytes are the main lever.
- The quantities judged (mean and second moments vs MKM, $Re_\tau$) are insensitive to round-off at $10^{-7}$ relative. Karp et al.
  found FP32 adequate for channel means and second moments in two incompressible codes; the sensitive items were the pressure
  budgets, higher moments written in FP32, and metrics computed in FP32.

## Expected gain and why
Same weak-scaling estimate as in [reduced-precision-transpose](reduced-precision-transpose.md): compute $\approx 0.4$, transposes
$\approx 0.6$ of a step at 32k cells per rank (model, ASSUMED network). Halving the bytes of both gives up to $\approx 0.45$;
$G = 0.3$ allows for kernels that are not purely bandwidth-bound and for the FP64 parts. Published: about 2x for memory-bound kernels
in Neko on an MI250X (FP32 vs FP64); 1.81x (FP32) and 1.39x (SPDP) per iteration on an A100 for an explicit finite-difference code.
CPU numbers in Siklósi et al. (Xeon 8592+, EPYC Genoa) are for half-precision variants and are not comparable.

## Costs and risks
- Medium-to-high effort: template the field type through `core/` (fields, transposes, FFT plans, halo datatypes) and `case/`. Every
  reduction and statistic needs an explicit accumulation type. Keep FP64 as a build option for the gate.
- Accuracy: the near-wall cells are small ($\Delta y_1 \approx 0.0096$) and the convective increments per step are small compared with
  the bulk velocity, which is exactly where FP32 increments lose digits. Must pass ADR-0003 with the A/B halves protocol.
- FFTW single-precision plans and `MPI_FLOAT` are standard; no portability risk.
- Makes [reduced-precision-transpose](reduced-precision-transpose.md) automatic. Do not add their gains.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| Neko, Simson (Karp et al. 2024, 2025) | papers | channel $Re_\tau \approx 550$ (and up to ~2000 in Simson); FP32 fine for means and second moments with FP64 time, statistics and dot products; ~2x on MI250X for a cylinder LES |
| OPS-based FD solver (Siklósi et al. 2025) | paper | compressible TGV $256^3$; FP32, SPDP, FP16 variants; speedups per iteration on A100, MI250X and CPUs |
| CaNS | build option | reportedly offers a single-precision build (not read; check in the T-007 survey) |

## How to measure it in our code
1. A build flag `-DCH395_REAL=float` with FP64 accumulators; `make test` must still pass with FP32 tolerances.
2. Laptop: `momentum`, `poisson`, `transpose` timers FP32 vs FP64 at the stock and x16 sizes; roofline position (A-005).
3. Accuracy: ADR-0007 halves protocol, plus the divergence norm and the bulk-velocity drift over $10^4$ steps.

## Used in our solvers
**A-046 step 1** (record `a046-momentum-roofline`, derived from registered timers): with A-049's key on, `momentum` (rhs + RK update) is
DRAM-bound at x16 np 4 on lab-4. It costs 23.3 core-ns per cell-stage against an in-cache floor of 7.6–8.0, implying 84–96 % of the
measured triad. In cache it is compute-bound, so this card's bytes lever applies only out of cache.

**A-046 slice 2** (record `a046-fp32-rk-tendencies`, merged #158; opt-in `momentum.tendency_fp32`): only the RK tendencies $R^{new}$, $R^{old}$
are FP32 (`core::FieldT<float>`); u, v, w, p, ν and all arithmetic stay FP64. That removes 48 of `momentum`'s ~184 B per cell-stage.
- lab-4, np 4, b f f b × 3: x16 step **−9.0 %**, `momentum` **−26.3 %** (pre-registered −7..−9 % / −20..−26 %: the fast edge). C1 (in cache)
  +1.1 %, inside ±3 %.
- Accuracy n = 3 by A-044's rule: SURVIVES (largest shift $v'^+$ −0.0042 / 0.0081; B.1 3/3). Default bitwise main.
- Next, not tried: the FP32 state itself (u, v, w, p, ν), the larger and riskier slice. `rhs` reads 32 B and the update 80 B of it per
  cell-stage, and the accuracy test would have to show the divergence and bulk drift too (step 3 above).

## References
- M. Karp et al., "Sensitivity of numerical simulations of turbulence to lower floating-point precision", CTR Proceedings of the Summer
  Program 2024. https://web.stanford.edu/group/ctr/ctrsp24/v05_KARP.pdf
- M. Karp et al., "Effects of lower floating-point precision on scale-resolving numerical simulations of turbulence" (2025); arXiv:2506.05150.
  https://arxiv.org/abs/2506.05150
- B. Siklósi, P. K. Sharma, D. J. Lusher, I. Z. Reguly, N. D. Sandham, "Reduced and mixed precision turbulent flow simulations using
  explicit finite difference schemes" (2025); arXiv:2505.20911. https://arxiv.org/abs/2505.20911
