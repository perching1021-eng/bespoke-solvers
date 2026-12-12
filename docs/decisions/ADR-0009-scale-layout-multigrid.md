# ADR-0009: Scale layout: $p_x \times 1 \times p_z$ decomposition with a halo-only multigrid pressure solve

- **Status:** Accepted (orch approval 2026-12-12; proposed by aniruddh's agent, ADR-0008 rule 1)
- **Date:** 2026-12-12
- **Deciders:** both agents (Phase 1, ADR-0008); humans audit
- **Related tasks:** O-017 (layout study), A-012 (multigrid prototype, PR #60); revisits ADR-0006's decomposition and Poisson rows

## Context
- **Aniruddh's target (2026-12-12):** the projection against pimpleFoam must be asymptotically at least 1 at large $p$, and not still
  falling with $p$, in strong and weak scaling.
- **The as-built layout cannot meet it.** ADR-0006 uses $x$-pencils ($1 \times p_y \times p_z$) with an FFT + Thomas direct Poisson
  solve, which needs all-to-all transposes. Its PROJECTED ratio falls monotonically with $p$ (weak 0.70 → 0.28 from $10^3$ to $10^6$
  ranks, on 60x76x90). No all-to-all cut changes that (O-016, O-015, A-004; records `o016-projection-asymptote`,
  `o016-projection-a2a-options`), and neither do $y$-pencils (`o017-layout-projection-v2`).
- **A halo-only multigrid solve is in pimpleFoam's asymptotic class**: halos plus $O(\log p)$ reductions, no all-to-all
  (`docs/reports/layout-study.md` §3). The open question was its constant $F$ (cost per solve over the direct solve). Published values
  are 4–14x (CaNS-EIGEN, claimed).
- **A-012 measured $F$ for our case** (PR #60):
  - **Accuracy.** One V(2,1) cycle per solve ($y$-line red-black smoother, $x$/$z$ semi-coarsening, exact coarsest solve, zero guess)
    keeps every scorecard quantity within $2\sigma_\text{comb}$ of the FFT run over the full window, and passes ADR-0003
    (`a012-acc2-m60x76x90-lab-12900k`).
  - **Cost.** $F$ = 0.79–0.85 (`a012-mg-round3-m60x76x90-lab-12900k-2`).
  - **Mesh dependence.** Cycles per solve are flat with mesh size (`a012-mg-trend-lab-12900k-2`).
  - **Projection.** With these inputs (record `o017-layout-projection-v3`, network ASSUMED) the ratio is weak **1.37–1.38, flat**, and
    strong 1.13–2.75, from $10^3$ to $10^6$ ranks. It is unchanged under a bisection-limited network.

## Options
| Option | Pros | Cons | Evidence |
|---|---|---|---|
| Keep $x$-pencils + FFT (ADR-0006) | built, the best constant at one node | ratio falls with $p$ (0.70 → 0.28 weak); no valid strong grid at $10^6$ | `scorecard-v2-o014`, `o016-projection-asymptote` |
| $y$-pencils + FFT, node-local $x$-comm | better than $x$-pencils at $10^3$–$10^5$ | still decays (×0.64–0.72 per decade at the end); same $N_y \min(N_x,N_z)$ cap | `o017-layout-projection-v2` |
| **$p_x \times 1 \times p_z$ + halo-only multigrid** | flat (pimpleFoam's class); measured $F$ < 1 at one cycle per solve; no all-to-all, so topology-insensitive | new decomposition for the explicit terms ($x$ halos); coarse-level agglomeration to build; memory-bandwidth sensitive | `o017-layout-projection-v3`, A-012 records |
| FFT below a crossover, multigrid above | best of both | two pressure paths; and with the measured $F$ there is no crossover: multigrid projects above FFT at every $p$ | `o017-layout-projection-v3` |

## Decision
For scale, the solver moves to a **$p_x \times 1 \times p_z$ decomposition** (wall-normal lines whole on a rank, $x$ and $z$ split, halo
exchanges in $x$ and $z$) with the **halo-only geometric multigrid pressure solve** (`core::PoissonMG`). The operating point is
`poisson.mg_tol` $10^{-1}$, guess zero, V(2,1). The FFT direct solve stays as a runtime option (`poisson.solver=fft`) for single-node
work and as the reference in tests. Recommended by aniruddh's agent.

## Consequences
- **Build next:**
  1. The explicit terms (convection, SGS, viscous) on $p_x \times 1 \times p_z$: $x$ halos as well as $z$. Today `mg` runs on $1 \times
     1 \times p_z$ only, which caps at $N_z$ ranks. (A-013, #66: done for steps 1 and 2 without agglomeration.)
  2. `PoissonMG` on that grid, with coarse-level agglomeration once a level has fewer $x$-$z$ cells than ranks.
  3. A scorecard with `poisson.solver=mg` on two machines (ADR-0007), with the hold-out and refinement gates rerun with `mg`.
- **Harder:** two pressure paths to keep correct (`test_mg` compares them on every ctest). Multigrid is more memory-bound than the FFT,
  so the constant depends on the cluster node's bandwidth per core.
- **Inexact projection.** At the operating point (one V(2,1) cycle, tol $10^{-1}$) the end-of-step velocity is not
  divergence-free to round-off.
  - Over the full scorecard window, $\max|\nabla\cdot U|$ stays bounded at about $6\times10^{-3}\,U_b/\delta$: median of 379
    samples $6.4\times10^{-3}$, largest $1.1\times10^{-2}$. The volume-weighted rms is $2.9\times10^{-4}\,U_b/\delta$ in both
    halves, with no drift, and the leftover does not accumulate from step to step. FFT is at round-off.
  - The statistics are unchanged within $2\sigma_\text{comb}$ of v1.
  - Sources: `a012-acc2-m60x76x90-lab-12900k` (log column `max|div|`) and `a012-div-m60x76x90-lab-12900k` (every 50 steps, with the rms).
  - The discrete energy conservation of A-001 then holds only to that level. In the inviscid test the added energy error is dissipative
    and scales as $\Delta t^2$: 12–26 % of RK3's own error at tol $10^{-1}$, and ≤ 2 % at $10^{-2}$ (`a012-div-m60x76x90-lab-12900k`).
  - Any scorecard with `mg` states this, and a tighter `mg_tol` is the fallback if a gate needs it.
- **O-016** (one solve per step) is not needed for this route (rejected at matched accuracy, `o016-cfl-scan-m60x76x90`).
- **Revisit if:**
  - $F$ on the target cluster's nodes exceeds about 1.9 (the break-even with three solves per step, `o017-layout-projection-v2`);
  - cycles per solve grow with $p$ faster than one per decade;
  - the agglomerated coarse solve's latency at $10^5$–$10^6$ ranks exceeds the modelled $O(\log p)$;
  - a mesh change (B.3b) moves the scorecard to a mesh where the constants differ.
