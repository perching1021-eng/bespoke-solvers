# Halo-only pressure solve: geometric multigrid with wall-normal line smoothing, warm-started

- **Category:** 2, 5
- **Kind:** technique
- **Evidence level:** verified for our case (A-012 prototype, records below); the 4–14x of others is claimed (CaNS-EIGEN's text)
- **Novelty:** established (geometric multigrid for the pressure Poisson equation; zebra $y$-line relaxation for wall-stretched grids)
- **Status:** prototype measured (A-012, branch `aniruddh/A-012-mg-prototype`); accuracy at the chosen tolerance passes on the full
  scorecard window; distributed layout beyond $z$-slabs not built
- **Measured gain for channel395 (A-012):** one V(2,1) cycle per solve meets a relative residual of $10^{-1}$, and at that tolerance
  the flow statistics stay within $2\sigma$ of the FFT run (ADR-0003 passes). The solve then costs **$F = 0.79$ of the FFT direct
  solve at np 1 and 0.85 at np 5** (60x76x90, 300-step runs; record `a012-mg-round3-m60x76x90-lab-12900k-2`), not the 4–14x
  feared from CaNS-EIGEN, because the projection is incremental and only needs a loose solve. **PROJECTED** with those inputs
  (O-017 v3, network ASSUMED): ratio to pimpleFoam **1.40, flat** in weak scaling from $10^3$ to $10^6$ ranks, and 1.14–2.76 in strong
  scaling (60x76x90), against 0.70 → 0.28 for the as-built FFT layout. The prediction before measuring was a flat 0.6–0.95.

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
(5x76x5 on 60x76x90) gathered and solved exactly by a separable DFT + Thomas per mode. Decomposition $1 \times 1 \times p_z$ only.

| quantity (60x76x90, `time.cfl 1`, `all`, guess zero) | value | record |
|---|---|---|
| convergence factor per V(2,1) cycle, random rhs (tests and bench) | 0.05–0.13 on 1–5 ranks; 0.22 / 0.53 on 40x50x30 with 3 / 6 ranks ($z$ blocks of 10 / 5) | `a012-mg-round3-m60x76x90-lab-12900k-2` |
| cycles per solve at tol $10^{-1}$ / $10^{-2}$ in real runs | 1.00 / 2.00 | same |
| $F$ at tol $10^{-1}$, np 1 / np 5 | 0.79 / 0.85 (fixed 1 cycle: 0.72 / 0.81) | same |
| $F$ at tol $10^{-2}$, np 1 / np 5 | 1.46 / 1.40 | same |
| time per step at np 5, tol $10^{-1}$ vs FFT | 25.6 vs 27.8 ms | same |
| warm start from the previous stage's increment | worse than zero (tol $10^{-1}$: 1.67 cycles) | same |
| accuracy at tol $10^{-1}$, full scorecard window | within $2\sigma_\text{comb}$ of FFT on all 5 quantities; ADR-0003 pass | A-012 d1 record (pending registration) |

**Why it beats the 4–14x of others:** they solve to $10^{-4}$ or tighter from scratch. Our projection is incremental: each RK stage
solves for a pressure increment, and the divergence an inexact solve leaves ($\Delta t$ times the residual) is removed by the next
projection, so a single cycle per solve is enough for the statistics. Tighter tolerances cost about $0.6F$ per extra cycle.

**Open:** an $x$–$z$ decomposition with coarse-level agglomeration for $p \gg N_z$ (the projection assumes it); cycles per solve on
larger meshes (bench: flat to $10^{-3}$ up to 240x76x360, job 273 on lab-2).

## Used in our solvers
`channel395`, runtime option `poisson.solver=mg` (A-012; default stays `fft` until the O-017 decision).

## References
- P. Costa, D. Palancha, J. Romero, R. Verzicco, M. Fatica, "A fast incompressible Navier–Stokes solver for non-uniform grids", arXiv:2603.09528 (2026), §4.2.1.
- H. Ibeid, L. Olson, W. Gropp, arXiv:1810.11883 (2020), §4.3, §5.1.2.
- A. Gholami, D. Malhotra, H. Sundar, G. Biros, SISC 38 (2016) C280, arXiv:1408.6497, §3, §5.
- J. Maes, M. Pringle, H. Menke, arXiv:2512.08438 (2025): OpenFOAM GAMG on ARCHER2 (read from the HTML; tables not checked).
- "Tweed relaxation: a new multigrid smoother for stretched structured grids", APS DFD 2012 abstract D5.1.
