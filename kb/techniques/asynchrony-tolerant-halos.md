# Asynchrony-tolerant (AT) stencils for the halo exchanges: communication- and synchronisation-avoiding RK

- **Category:** 6, 5, 3
- **Kind:** technique
- **Evidence level:** claimed (papers; compressible solvers only, up to 262 144 and 18 432 cores)
- **Novelty:** recent (Donzis & Aditya 2014 onward; 3D DNS 2020–2021; reacting flows 2023; multiblock 2025). **Novel for us:** no
  application to an incompressible solver with a global pressure solve was found.
- **Status:** idea
- **Predicted gain for channel395:** halo latency and the synchronisation it implies, but *not* the all-to-alls, which dominate our step
  at scale. Estimate $G \approx 0.05$–$0.1$ at $p = 10^3$–$10^4$, only after [pressure-once-per-rk-step](pressure-once-per-rk-step.md).
  Later phase: needs $\ge 10^4$ ranks (and noisy nodes) to show.

## Idea
Asynchrony-tolerant schemes (Donzis & Aditya 2014; Aditya & Donzis 2017) let a rank compute its boundary points with halo values that
are one or more steps old. Plain stencils lose accuracy (they drop to first order or worse when the delay is random); AT stencils use
extra points in space and in time (old levels) so that the truncation error stays at the design order despite the delay. Two
algorithms are built on them (Kumari & Donzis 2020):
- **Synchronisation-avoiding (SAA):** post non-blocking halo exchanges and never wait; use whatever data has arrived. Random delays.
- **Communication-avoiding (CAA):** exchange only every $L$ steps (or once per step with wide ghost layers, computing all RK stages
  redundantly in the ghost region); fixed, periodic delays, fewer and larger messages.

Kumari et al. (2023) also show the multi-stage RK version: all stages are computed locally on extended ghost layers, so the code
communicates once per step instead of once per stage.

## When it applies (preconditions)
- The halo exchanges (and the waiting they cause) are a significant part of the step, and nothing else synchronises globally between
  them. **This fails for us at every stage today:** each RK stage ends with a global FFT/tridiagonal pressure solve, which is a set of
  all-to-alls, i.e. a global barrier. SAA's tolerance to random delays is then useless; whatever delay a rank absorbs is paid at the
  next all-to-all.
- With [pressure-once-per-rk-step](pressure-once-per-rk-step.md), stages 1–2 have no global solve. Then the CAA variant fits: one wide
  halo exchange per step (velocity and $\nu_t$, ghost width 3× the stencil) replaces the per-stage exchanges of stages 1–2.

## Expected gain and why
We do about 4 halo exchanges per stage (`exchangeAll(U)`, `exchangeAll(nu)`, `exchange(U)` for the divergence, `exchange(phi)`;
`case/channel.cpp`). The laptop `halo` timer is 2.4 % of a step (1.94 s of 81.5 s, run record
`runs/2026-12-11-aniruddh-o006-halves-new-scheme`). With the `bench/model` latency term (ASSUMED $\alpha_{p2p} = 2\,\mu$s, about 8
neighbour messages per exchange) at $p = 1024$ on the stock mesh: halos $\approx 0.2$ ms vs all-to-alls $\approx 0.77$ ms per step, so up to
$\sim 0.2$ of the step. CAA after pressure-once removes about half of that: $G \approx 0.1$ at best in the strong-scaling regime; less
in weak scaling, where the all-to-all bandwidth dominates. Published gains (2.5–4x over synchronous: Arumugam et al. 2025, up to
18 432 cores) are for explicit compressible codes, whose step has no global solve; they do not transfer.

## Costs and risks
- Medium-to-high effort: AT stencils for the staggered convection and WALE operators, wider ghost layers, redundant computation, and
  stage bookkeeping. It locks in pressure-once.
- Accuracy: AT schemes keep the order, but the energy-conserving property of the staggered convection (A-001) is not guaranteed at the
  delayed points. The gate decides.
- The supervisor's own line of work (Prof. Konduri Aditya), so it is worth an honest card even with a low score. The interesting open
  question for us is a **delay-tolerant pressure solve** (e.g. overlapping the last projection with the next step's explicit RHS using
  an extrapolated pressure, with a correction); no published scheme was found for that (searched: asynchronous / delay-tolerant /
  pipelined projection, incompressible). That would be our idea and would need analysis before any code.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| Kumari & Donzis (JCP, arXiv 2020) | paper | 3D compressible DNS with 4th-order AT schemes, AB2; scalability shown up to 262 144 processors |
| Kumari et al. 2023 (JCP 477) | paper | AT schemes for reacting flows (1D tests); RK stages computed locally, one exchange per step; accuracy only, no timings |
| COMP-SQUARE (Arumugam, Goswami, Vadlamani, Aditya 2025) | paper | curvilinear multiblock compressible; CAA/SAA with AT up to 18 432 cores; ~2.5–4.3x over synchronous (TGV, airfoil) |
| Ghosh et al. 2022 | paper | asynchronous SOR for a multiphase pressure Poisson equation (one-sided MPI, 200 PEs, ~6x over synchronous SOR); iterative solver, not applicable to our direct solve |

## How to measure it in our code
1. Now: add the halo latency to the `bench/model` projection explicitly (messages per exchange × exchanges per step) and re-check the
   halo share at $p = 10^3$–$10^4$ once A-003's timers exist.
2. After pressure-once: implement CAA with wide ghosts for stages 1–2 (synchronous, no AT stencils needed for a fixed one-step-per-exchange
   pattern) and measure `halo` on the cluster. Only then consider AT stencils for larger $L$.

## Used in our solvers
Not used.

## References
- D. A. Donzis, K. Aditya, "Asynchronous finite-difference schemes for partial differential equations", *J. Comput. Phys.* 274 (2014) 370–392.
- K. Aditya, D. A. Donzis, "High-order asynchrony-tolerant finite difference schemes for partial differential equations",
  *J. Comput. Phys.* 350 (2017); arXiv:1702.00496. https://arxiv.org/abs/1702.00496
- K. Kumari, D. A. Donzis, "Direct numerical simulations of turbulent flows using high-order asynchrony-tolerant schemes: accuracy and
  performance", *J. Comput. Phys.*; arXiv:2003.10561. https://arxiv.org/abs/2003.10561
- K. Kumari, E. Cleary, S. Desai, D. A. Donzis, J. H. Chen, K. Aditya, "Evaluation of finite difference based asynchronous partial
  differential equations solver for reacting flows", *J. Comput. Phys.* 477 (2023) 111906. https://eprints.iisc.ac.in/80285/
- A. K. Arumugam, S. K. Goswami, N. R. Vadlamani, K. Aditya, "Accuracy and scalability of asynchronous compressible flow solver for
  transitional flows" (2025); arXiv:2506.03027. https://arxiv.org/abs/2506.03027
- S. Ghosh, J. Lu, V. Gupta, G. Tryggvason, "Communication-efficient algorithms for solving pressure Poisson equation for multiphase flows
  using parallel computers" (2022); arXiv:2202.10548. https://arxiv.org/abs/2202.10548
