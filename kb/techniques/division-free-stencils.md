# Division-free stencils: multiply by precomputed reciprocals of the grid lengths

- **Category:** 4
- **Kind:** technique
- **Evidence level:** claimed (vendor instruction tables; the compiler behaviour is standard IEEE semantics); our kernel count is verified by
  reading `channel_rhs.cpp`
- **Novelty:** established (a textbook optimisation; `-ffast-math`/`-freciprocal-math` do it globally), but **our idea** as the explanation
  of A-005's "compute-bound" momentum kernel
- **Status:** queued (A-049)
- **Predicted gain for channel395:** cost per cell-step. `momentum` −50 to −75 %, step −18 to −26 % on the v7 mesh (C1 np 4), headline
  cost factor ×1.22–1.35 if accuracy holds (rounding-level change, so it should). At scale it acts on the compute share of ours' step
  (63 % at weak $10^3$ in v10): about +10–15 %, not projected yet.

## Idea
`Channel::rhs` computes convection and the viscous stress on the staggered mesh. Every difference is divided by a grid length:
$\Delta x$, $\Delta z$, $\Delta y_j$, $\Delta y_{j-1}$, $h_j$, $h_{j+1}$. These are invariant along an $x$ row. That is **48 divisions per cell per
stage**, 16 per velocity component. Without `-ffast-math` or `-freciprocal-math`, IEEE semantics forbid the compiler from replacing
$a/d$ by $a\cdot(1/d)$, so every one is a vector division. Multiplying by reciprocals computed once per row removes all 48.

## When it applies (preconditions)
- Stencil kernels whose divisors are invariant along the vectorised loop: grid metrics on a tensor-product mesh (uniform in $x$ and $z$,
  graded in $y$ only, as here).
- The build keeps IEEE division (no fast-math), which we want for reproducibility: the change is made explicit in the source, opt-in.

## Expected gain and why
- **Bound:** division throughput. On Golden Cove (the lab desktops) `vdivpd ymm` has a reciprocal throughput of about 8 cycles for 4 lanes,
  i.e. about 2 cycles per element. Sapphire Rapids `vdivpd zmm` is about 16 cycles for 8 lanes, the same per element; Zen 4 about 1.25.
  Multiplications run at 0.5 cycles per vector.
- 48 divisions × 2 cycles ≈ 96 cycles ≈ 19.6 ns at 4.9 GHz, against the measured 22.2 ns per cell per stage, which is the same at every
  size (A-005, `a005-rhs-split-lab-12900k-4`). So most of the kernel's time is plausibly divisions, which explains why it looked
  "compute-bound" at about 12 % of the FP64 FMA peak.
- After the change the kernel should become bound by loads (about 40 vector loads per component per vector of cells) or by FMAs: an
  estimated 4–8 ns per cell per stage.

## Costs and risks
- Rounding: $a\cdot(1/d)$ differs from $a/d$ by at most about 1 ulp. That is a rounding-level change, judged like A-034/A-035, against
  our own realisation ensemble rather than bitwise.
- The code is templated (`rhsT<Recip>`) so the default stays the original expressions.
- The same pattern exists elsewhere, outside A-049's one change: the projection's divergence and correction (7 per cell per solve), the RK
  update's pressure gradient (3), the CFL (3 per step) and WALE's gradient (9).

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| ours | `solvers/channel395/src/case/channel_rhs.cpp:Channel::rhs` @ 733b842 | 48 divisions per cell per stage by row-invariant lengths |
| ours (multigrid) | `src/core/poisson_mg.cpp` (`L.inv`, `L.cp`) | already stores reciprocal pivots: not division-bound |

## How to measure it in our code
The timers `momentum` and `step`, default against `momentum.reciprocal=true`, on C1 np 4, ABBA × 3 on an idle lab machine (A-049, job 407).
Accuracy: 3 realisations against the five CFL-1.0 realisations with A-044's rule.

## Used in our solvers
Branch `aniruddh/A-049-reciprocal-rhs` (opt-in `momentum.reciprocal`).

## References
- Intel and AMD instruction latency/throughput tables (uops.info; Agner Fog, "Instruction tables").
- GCC manual, `-freciprocal-math`.
