# Division-free stencils: multiply by precomputed reciprocals of the grid lengths

- **Category:** 4
- **Kind:** technique
- **Evidence level:** claimed (vendor instruction tables; the compiler behaviour is standard IEEE semantics); our kernel count is verified by
  reading `channel_rhs.cpp`
- **Novelty:** established (a textbook optimisation; `-ffast-math`/`-freciprocal-math` do it globally), but **our idea** as the explanation
  of A-005's "compute-bound" momentum kernel
- **Status:** **adopted, default** (A-049, #151, default since 2026-12-14; accuracy n = 3 survives); A-050 extends it (**adopted, default since 2026-12-16**, #155 and A-071; accuracy n = 3 survives). A-049's timing **passes** its bar (`momentum` −64.7 %, step −22.3 % on C1 np 4, record
  `a049-division-free-momentum`); opt-in key `momentum.reciprocal` in PR #151; accuracy judged by the v8 D1 candidate's gates (key on)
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

## Measured (A-049, lab-4 job 407, record `a049-division-free-momentum`)
| key | ms/step, C1 np 4 (median, n = 6) | `momentum` ms/step | ns per cell per stage |
|---|---|---|---|
| false (default) | 4.611 | 1.608 | 22.3 |
| true | 3.585 | 0.568 | 7.9 |
| ratio | 0.7775 (−22.3 %) | 0.3534 (−64.7 %) | |

- Predicted −50 to −75 % (`momentum`) and −18 to −26 % (step): both in range. The ranges of the six ABBA repeats do not overlap.
- Removing the divisions took 14.4 of the 22.3 ns, against 19.6 ns for 48 divisions at 2 cycles each: about three quarters of the division
  time was exposed.
- **Rounding:** the reciprocals change the fields at FP64 rounding level (2–7e-15 after 40 steps with the FP64 multigrid or FFT, job 412).
  The mixed-precision multigrid (FP32 correction) amplifies that to about 1e-10 within 40 steps; it would do so for any rounding-level
  change, so such changes are judged by the accuracy rule, not bitwise. Predicted < 1e-12 with the v7 keys: **missed** for that reason.
- **Accuracy** (n = 3, runs 408 / 416 / 410, C1 base, key on, A-044's rule against the R1–R5 ensemble): **SURVIVES**. All six statistics are
  within tolerance (largest: $u'^+$ +0.0019 / 0.0037), and B.1 passes in all three. The v8 candidate scorecard (`scorecard-v8-candidate-d1-recip`,
  verified by orch) runs with the key on, and its gates pass too.
- **At x16 np 4 the gain is smaller.** The v8 candidate's per-point timers show `momentum` still at 35 % of the step there, against 16 % at C1
  np 4. A-046 step 1 (run record `a046-momentum-roofline`) confirms why: with the divisions gone, the kernel costs 23.3 core-ns per cell-stage
  at x16 np 4 against an in-cache floor of 7.6–8.0, an implied 27–32 GB/s against 32.9 GB/s triad (84–96 %): DRAM-bound when 4 ranks share
  memory. Out of cache the next lever is bytes, not divisions (A-046's FP32 RK tendencies, opt-in, in test).
- **Not a claim:** a component timing on one machine. A speedup is quoted only from a CLAIMABLE scorecard; the default is Aniruddh's choice.

## A-050: the other per-cell divisions (`projection.reciprocal`, opt-in, merged #155; record `a050-division-free-projection`)
- The divergence (4), the velocity correction (3) and the RK update's pressure gradient (3): 10 divisions per cell per stage, in loops the compiler may
  leave scalar. Each loop is replaced by per-row reciprocal coefficients.
- Timing (lab-4 job 411, C1 np 4): step with both keys / A-049 alone **0.9564 (−4.4 %)**, against the pre-registered −4 to −8 %; ranges disjoint.
  `poisson` minus the solve fell 18 % and `momentum` 8 % (the RK update sits in it). Both keys against the default: 0.7388.
- Accuracy (n = 3, both keys): **SURVIVES** (largest shift $u'^+$ +0.0026 / 0.0037; B.1 3/3).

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
Branch `aniruddh/A-049-reciprocal-rhs` (opt-in `momentum.reciprocal`), PR #151. Enabled in the v8 D1 candidate scorecard.

## References
- Intel and AMD instruction latency/throughput tables (uops.info; Agner Fog, "Instruction tables").
- GCC manual, `-freciprocal-math`.
