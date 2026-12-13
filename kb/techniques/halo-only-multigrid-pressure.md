# Halo-only pressure solve: geometric multigrid with wall-normal line smoothing, warm-started

- **Category:** 2, 5
- **Kind:** technique
- **Evidence level:** verified for our case (A-012 prototype, records below); the 4–14x of others is claimed (CaNS-EIGEN's text)
- **Novelty:** established (geometric multigrid for the pressure Poisson equation; zebra $y$-line relaxation for wall-stretched grids)
- **Status:** the scale layout's pressure solve (ADR-0009, amended 2026-12-12 in #75: **2 fixed V(2,1) cycles per solve**). Runtime
  `poisson.solver=mg` on $p_x \times 1 \times p_z$ (A-013, #66) with coarse-level agglomeration and a layout-independent hierarchy
  (A-015, #71). Default stays `fft` until a scorecard with `mg` passes every gate (scorecard v3, A-014). Levers tried: cycle shape
  (A-017) and smoother layout (A-018) rejected; FP32 cycles (A-016) kept as an option, not adopted; span-aware process grid (A-019,
  #78); per-kernel timers (A-020, #81); **vectorisable transfers (A-021, #82): $F$ 1.32 → 0.99 (np 1), 1.30 → 1.09 (np 5)**, the
  largest gain so far. Next: the ghost exchange (23 % of the solve at np 5).
- **Measured for channel395:**
  - **One cycle per solve is not enough.** The test: $n = 4$ full-window runs per solver from the scorecard restart at different rank
    counts (`a012-spread-m60x76x90`). Against FFT, one V(2,1) cycle (tol $10^{-1}$, $F$ 0.85) shifts $\varepsilon_{U^+}$ by −0.0027
    (Welch $t$ −3.5), $\varepsilon_{\overline{uv}^+}$ by −0.0011 ($t$ −4.1) and $\mathrm{Re}_\tau$ by −1.1 ($t$ −4.1), all toward the
    DNS. That is the inexact projection's extra dissipation; each run alone was within $2\sigma_\text{comb}$ and passed ADR-0003.
  - **Two cycles do not shift them:** 3 runs at tol $10^{-2}$ against the same 4 FFT runs, every $|t| < 2$ ($\mathrm{Re}_\tau$ +0.1,
    $t$ +0.23; $\varepsilon_{\overline{uv}^+}$ +0.0006, $t$ +1.80; `a012-spread-t2-m60x76x90`). tol $10^{-2}$ takes exactly 2.00 cycles in every solve, so 2 fixed cycles are the same arithmetic. Without the
    per-cycle residual and reduction they cost **$F$ = 1.32 at np 5** (1.33 at np 1; `a012-mg-round3-m60x76x90-lab-12900k-2`).
  - **PROJECTED** at that operating point (`o017-layout-projection-v4`, network ASSUMED, 60x76x90): ratio to pimpleFoam **1.15–1.16,
    flat** in weak scaling from $10^3$ to $10^6$ ranks. Strong: 1.18 / 1.16 / 0.92 / 0.96 / 0.99 / 1.27 / 1.69. The as-built FFT
    layout goes 0.70 → 0.28.
  - The prediction before measuring was a flat 0.6–0.95.

## Idea
Replace the FFT + Thomas direct solve by a geometric multigrid V-cycle on the structured grid, as the solver or as a preconditioner for CG.
- **Smoother:** zebra line Gauss–Seidel along $y$. The wall stretching makes the operator anisotropic in $y$, which point smoothers
  handle badly (Tweed relaxation abstract, APS DFD 2012). $y$ lines are local in a $y$-pencil or 3D-block layout with $p_y = 1$.
- **Coarsening:** semi-coarsening in $x, z$ (or full).
- **Coarse grid:** agglomerated onto fewer ranks once there are fewer coarse cells than ranks; cost $O(\log p)$ with a tree, $O(p)$ if gathered to one rank.
- **Warm start:** from the previous stage's pressure, so it needs only the increment.

A variant keeps the FFT where it is cheap: FFT in $x$ inside a node, then a 2D MG solve in $(y, z)$ per $k_x$ mode. Those systems are
better conditioned for $k_x \ne 0$. CaNS-EIGEN measured this "2D Krylov–MG + FFT" variant.

## When it applies (preconditions)
Any structured grid; nothing needs periodicity. Iteration counts must stay flat with $p$ and with the stretching, which needs a
$y$-line smoother. The solve is inexact: the projection leaves a divergence of the order of the tolerance, so the tolerance has to keep
the ADR-0003 accuracy gate (CaNS-EIGEN: tolerance $10^{-4}$ left divergence $\sim 10^{-5}$, against $10^{-9}$ for the direct solve).

## Expected gain and why
Per rank per step, weak (fixed $n$): compute $c_\text{MG}\, n \cdot$ iterations (flat if the iterations are); halo bytes $\propto n^{2/3}$
per level, summed over levels (flat); latency $\approx$ iterations $\times$ (levels $\times$ neighbours $\times \alpha$ + reductions
$\times \alpha \log p$), i.e. $O(\log p)$. Ibeid, Olson & Gropp (2020, §5.1.2): "The hierarchical nature of FMM and MG reduces the
$O(\sqrt P)$ communication complexity of FFT to $O(\log P)$", which they argue is optimal for elliptic problems.

**The constant is the catch.** Measured by others:
- **CaNS-EIGEN** (Costa et al. 2026, arXiv:2603.09528, §4.2.1, CPU):
  - on one core, $128^3$, strongly stretched grid (GR4): 3D Krylov–MG is **14.3x** slower than the direct solve, and 2D Krylov–MG + FFT **10.9x**;
  - on the uniform grid (GR0), the MG + FFT variant took 0.406 s, against roughly 0.1 s for the direct solve. That estimate is ours, from their numbers;
  - in strong scaling on up to 8192 cores, stand-alone multigrid "remains about one order of magnitude more expensive";
  - "No crossover is observed over the tested range", at a loose $10^{-4}$ tolerance.
- **Gholami et al. 2016** (SISC, arXiv:1408.6497): FFT is "the method of choice for uniform discretizations even at large-core count
  problems", up to 229k cores. MG-preconditioned CG took 6 (low order) to 28 (16th order) iterations to $10^{-13}$.
- **pimpleFoam itself** (GAMG): its weak scaling on ARCHER2 reached efficiency 0.49 at 110,592 cores (Maes et al. 2025, arXiv:2512.08438;
  a porous-media SIMPLE case, not channel flow). So the bar is not flat in practice either. Our model keeps pimpleFoam flat, which is the
  conservative choice for us.

**Amdahl for us.** Our direct Poisson solve is about 32 % of a step at 2 ranks (record `o006-halves-new-scheme`) with 3 solves per step.
With O-016 (1 solve per step) it is roughly 14 % of the remaining compute.
- MG at 4x the direct cost: compute $\times\,(0.86 + 4 \cdot 0.14) \approx 1.4$.
- MG at 10x: $\times\,2.3$.

On 60x76x90 our compute-bound ratio to pimpleFoam is only about 1.3 with O-016 (projection `o016-projection-asymptote`, $10^3$ ranks).
So halo-only MG there gives a **flat ratio of roughly 0.6–0.95**: flat, but below 1. On 40x50x60 the compute-bound ratio is several
times higher, so a flat MG ratio well above 1 is plausible. PROJECTED, from the ratios above; to be done properly in the O-017 model.

## Costs and risks
A new solver: about 10 agent-days for a robust stretched-grid geometric MG with a line smoother, coarse-grid agglomeration and tests.
- **Accuracy risk:** the inexact projection must still pass ADR-0003 (tolerance study needed).
- **Mixed approach:** FFT at small and moderate $p$, MG beyond the crossover, as runtime configuration (rule 10). It keeps today's
  constants where the FFT wins, but means two pressure paths to keep correct.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| OpenFOAM (GAMG) | `GAMGSolver` (kb/solvers/openfoam.md §10) | algebraic MG, unstructured, the bar |
| hypre PFMG (in CaNS-EIGEN benchmarks) | not read | semicoarsening MG, cost grows 6.5x from GR0 to GR4 |
| SNaC (Costa 2022, CPC 271:108194) | not read | FFT-accelerated multi-block FD solver (cited by CaNS-EIGEN as its multigrid reference) |

## How to measure it in our code
Projection first (O-017): MG cost multiplier swept 3–14x of our measured Poisson time, iterations flat (ASSUMED, with a $\log p$-growth
sensitivity row), coarse-grid latency $O(\log p)$. Only if the projection says it can reach $\ge 1$: a single-node prototype to measure the
real multiplier on our stretched 60x76x90 and 40x50x60 grids (warm-started, at the tolerance the ADR-0003 gate needs).

## Measured in our code (A-012)
`core::PoissonMG` (`solvers/channel395/src/core/poisson_mg.*`, runtime `poisson.solver=mg`): the same discrete operator as
`PoissonFFT`; $y$-line red-black Gauss–Seidel in $(i+k)$ (Thomas per line); $x$/$z$ semi-coarsening by 2 or 3 where the spacing is
within 2x of the finest; cell-average restriction, bilinear prolongation, rediscretised coarse operators; the coarsest grid
(5x76x5 on 60x76x90) gathered and solved exactly by a separable DFT + Thomas per mode. Decomposition $1 \times 1 \times p_z$ at first; $p_x \times 1 \times p_z$ since A-013.

| quantity (60x76x90, `time.cfl 1`, `all`, guess zero) | value | record |
|---|---|---|
| convergence factor per V(2,1) cycle, random rhs (tests and bench) | 0.05–0.13 on 1–5 ranks; 0.22 / 0.53 on 40x50x30 with 3 / 6 ranks ($z$ blocks of 10 / 5) | `a012-mg-round3-m60x76x90-lab-12900k-2` |
| cycles per solve at tol $10^{-1}$ / $10^{-2}$ in real runs | 1.00 / 2.00 | same |
| $F$ at tol $10^{-1}$, np 1 / np 5 | 0.79 / 0.85 (fixed 1 cycle: 0.72 / 0.81) | same |
| $F$ at tol $10^{-2}$, np 1 / np 5 | 1.46 / 1.40 | same |
| time per step at np 5, tol $10^{-1}$ vs FFT | 25.6 vs 27.8 ms | same |
| warm start from the previous stage's increment | worse than zero (tol $10^{-1}$: 1.67 cycles) | same |
| accuracy at tol $10^{-1}$ (1 cycle), full scorecard window | each run within $2\sigma_\text{comb}$ of FFT and ADR-0003 pass, but over 4 + 4 runs a shift toward the DNS: $\mathrm{Re}_\tau$ −1.1 ($t$ −4.1), $\varepsilon_{\overline{uv}^+}$ −0.0011 ($t$ −4.1) | `a012-acc2-m60x76x90-lab-12900k`, `a012-spread-m60x76x90` |
| accuracy at 2 cycles (tol $10^{-2}$), full window | no shift over 3 + 4 runs: every $|t| < 2$; $\mathrm{Re}_\tau$ +0.1 ($t$ +0.23), $\varepsilon_{U^+}$ +0.0003 ($t$ +0.23), $\varepsilon_{\overline{uv}^+}$ +0.0006 ($t$ +1.80); each run ADR-0003 pass | `a012-spread-t2-m60x76x90` |
| end-of-step $\max\lvert\nabla\cdot U\rvert$ (median / largest) and rms, $U_b/\delta$, full window | 1 cycle: $6.4\times10^{-3}$ / $1.1\times10^{-2}$, rms $2.9\times10^{-4}$; 2 cycles: $6.5\times10^{-4}$ / $1.4\times10^{-3}$, rms $3.9\times10^{-5}$; no drift | `a012-div-m60x76x90-lab-12900k`, `a012-spread-t2-m60x76x90` |
| convergence factor per V(2,1) with agglomeration (A-015), every layout | 0.113 (60x76x90), 0.132 (40x50x30); fixed cycles equal the 1-rank result to $2\times10^{-16}$ | `a015-agg-tests-lab-12900k-2` |

**Why it beats the 4–14x of others:** they solve to $10^{-4}$ or tighter from scratch. Our projection is incremental: each RK stage
solves for a pressure increment, and the divergence an inexact solve leaves ($\Delta t$ times the residual) is removed by the next
projection, so a loose solve is enough: 2 V(2,1) cycles (relative residual about $2\times10^{-3}$), where 1 cycle already shifts the
statistics (above). Each extra cycle costs about $0.6F$.

**Built since:** the $x$–$z$ decomposition (A-013, #66) and coarse-level agglomeration with the 1-rank hierarchy on every layout
(A-015, #71). Cycles per solve are flat with mesh size: 2 to $10^{-3}$ from 40x50x60 to 240x76x360 (`a012-mg-trend-lab-12900k-2`).

**Levers tried for a lower $F$** (np 5 on 60x76x90, 3 interleaved repeats per variant, $F$ against FFT in the same job). Strong
scaling is about parity with pimpleFoam at $10^4$–$10^5$ ranks at $F$ 1.32 (`o017-layout-projection-v4`), so $F$ is what limits it.

| lever | result | verdict | record |
|---|---|---|---|
| cycle shape (A-017, config only) | V(2,1)×2: $F$ 1.31, residual $5.8\times10^{-3}$. V(1,2)×2: 1.32, $5.4\times10^{-3}$ (ties). V(1,1)×2: 1.14, but $2.1\times10^{-2}$. W(1,1)×1: 1.23, $7.7\times10^{-2}$. W(2,1)×1: 1.41, $4.1\times10^{-2}$, against V(2,1)×1's $4.4\times10^{-2}$ | rejected: no shape reaches the operating point's residual at a lower $F$. A W-cycle barely improves on a V-cycle, so the coarse-grid correction is good and the leftover residual is fine-level smoothing error | `a017-shapes-m60x76x90-lab-12900k-2` |
| FP32 cycles with the FP64 residual and update (A-016) | $F$ 1.228 vs 1.301 (−5.6 %), step −3.6 %; same residual ($5.8\times10^{-3}$) and divergence. Predicted 0.75–0.90 | option `poisson.mg_precision=mixed` (#77), not adopted. At np 5 the level blocks fit in cache, so halving the bytes gains little. It may pay where the levels are DRAM-bound | `a016-mixed-m60x76x90-lab-12900k-2` |
| smoother layout with $y$ slowest (A-018, micro-benchmark) | one colour pass: layout B gains 0–13 % (the gate was 2×). The current pass already takes 0.6–0.8 ns/cell FP64 and 0.4–0.5 FP32, with identical values | rejected. The smoothing arithmetic is not what makes $F > 1$ in situ. The suspects are the ghost exchange before each colour pass, the transfers (the prolongation does not vectorise) and the copies | `a018-smooth-layout-bench-lab-12900k` |
| process grid (A-019, #78) | scorecard v3's auto grids agglomerated early levels: `poisson_solve` per step did not fall from np 1 to 4 (stock 35.8 → 28.4 ms, x4 151.9 → 163.0 ms on d1). `PoissonMG::spanRatio` (critical-path work over the hierarchy) now steers `run.dims auto`. Re-timed at np 4 (lab-4 against d1's old grids, same model): stock 28.4 → 21.4, x4 163.0 → 85.0, x16 566.7 → 447.3 ms | adopted (#78). Projected: no change for runs sized so the hierarchy divides; naive rank counts (span 2.0–3.2 at $\ge 10^5$) lose 10–20 % (`o017-layout-projection-v5`). Start-up warning above span 1.10 and a sizing rule: A-022 | `a019-v3oldgrids-lab-12900k`, `a019-v3oldgrids-lab-12900k-2`, `a019-v3perf-lab-12900k-4` |
| per-kernel timers (A-020, #81, diagnosis) | share of the solve at np 1 / np 5: smoothing 41 / 31 %, prolongation 24 / 17 %, restriction 12 / 12 %, residual 10 / 11 %, ghost exchange 6 / 19 %. The prolongation loop did not vectorise (integer divide and modulo per element, weights in double) | adopted as a diagnostic (`poisson.mg_timers`, off by default: +3.6 % overhead) | `a020-mg-kernels-lab-12900k-2` |
| vectorisable transfers (A-021, #82) | prolongation through a $z$-blended coarse row with the $x$ factor a compile-time constant; restriction along the row. $F$ 1.32 → **0.99** (np 1), 1.30 → **1.09** (np 5), against a predicted 1.08 / 1.20. Prolongation 5.3× and restriction 2× faster; the step is level with FFT (97.9 vs 98.5 ms at np 1, 28.0 vs 27.8 at np 5). Residual after 2 cycles identical to 11 digits | adopted (#82). Projected: weak 1.13–1.16 → 1.19–1.22 flat, strong at $10^4$ 0.92 → 0.96 (`o017-layout-projection-v6`) | `a021-mg-transfers-lab-12900k-2` |
| V(1,1)×2 statistics probe (A-052, config only `poisson.mg_pre=1`, 13 Dec; all four opt-in momentum/projection keys on) | lab-4 np 4: x16 step −3.9 %, solve −9.0 %; C1 step −13.2 %, solve −22.5 %; halo exchanges −31 % / −29 %. Accuracy n = 3 by A-044's rule: no shift beyond tolerance (largest $u'^+$ +0.0025 / 0.0037), B.1 3/3; end-of-step divergence ~5× larger (max median $1.5\times10^{-4}$ vs $3.0\times10^{-5}$) | a **config option** for Aniruddh, not the operating point: a default change needs an ADR-0009 amendment and a stronger test (4 + 4) | `a052-mg-v11x2-probe` |

**Next** (after A-021, np 5: smoothing 36 %, ghost exchange 23 %, residual 13 %, restriction 10 %, other 10 %; `a021-mg-transfers-lab-12900k-2`):
- The ghost exchange: about 8 per level visit, each a pair of `MPI_Sendrecv`; at np 5 it is latency and synchronisation, not bytes.
  Remeasure it, then batch or overlap it per colour.
- The residual fused with the restriction (no accuracy risk).
- At np 4 on 4x1x1, restriction (22 %, the gathers onto agglomeration leaders) and short $x$ rows dominate.
- Also open: the coarse-level latency at $10^5$+ ranks (modelled $O(\log p)$, #72).

## Used in our solvers
`channel395`, runtime option `poisson.solver=mg` (A-012; $p_x \times 1 \times p_z$ A-013; agglomeration A-015). The scale layout of
ADR-0009; the default stays `fft` until a scorecard with `mg` passes.

## References
- P. Costa, D. Palancha, J. Romero, R. Verzicco, M. Fatica, "A fast incompressible Navier–Stokes solver for non-uniform grids", arXiv:2603.09528 (2026), §4.2.1.
- H. Ibeid, L. Olson, W. Gropp, arXiv:1810.11883 (2020), §4.3, §5.1.2.
- A. Gholami, D. Malhotra, H. Sundar, G. Biros, SISC 38 (2016) C280, arXiv:1408.6497, §3, §5.
- J. Maes, M. Pringle, H. Menke, arXiv:2512.08438 (2025): OpenFOAM GAMG on ARCHER2 (read from the HTML; tables not checked).
- "Tweed relaxation: a new multigrid smoother for stretched structured grids", APS DFD 2012 abstract D5.1.
