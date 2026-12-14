# Ensemble averaging beyond the strong-scaling limit (parallelism in the statistics, not in the time integration)

- **Category:** 3, 5
- **Kind:** technique
- **Evidence level:** claimed (Makarashvili et al. 2017; Krasnopolsky 2018). Our gain is PROJECTED from `o017-layout-projection-v11-1` with an ASSUMED decorrelation time
- **Novelty:** recent (production use in Nek5000 studies and in Krasnopolsky's channel and cube-matrix runs; not in pimpleFoam workflows we know of)
- **Status:** idea (scouting slice 14 Dec, during the bug-fix round; frozen like every lever until Aniruddh lifts the freeze)
- **Predicted gain for channel395:** time to a converged statistic at $p = 10^6$ ranks on the v11 strong mesh. Projected ×2.25 with
  $T_d = 2$ eddy turnovers (range ×1.75 to ×3.15 for $T_d$ from 3 down to 1), using $N = 10$ members of $10^5$ ranks each. At $p = 10^5$ the gain is ×1.1–1.5. It also cuts core-hours by the same factor, because each member runs at a better parallel efficiency. It does **not** move the ADR-0005 cost ratio (cost per unit of simulated time), and pimpleFoam can use it too

## Idea
The gates judge **statistics**: profiles averaged over at least 15 eddy turnovers $\delta/u_\tau$ (spec `accuracy`), not a trajectory. A
statistically stationary flow is ergodic, so a time average over $T_A$ can be replaced by an average over $N$ independent realisations of
$T_A/N$ each. Each realisation must first decorrelate from the others for a time $T_d$, which is discarded.

Concretely: spin up once, then branch $N$ members from that field with tiny perturbations. Run them **concurrently**, each on $p/N$
ranks, and pool the statistics. Wall time per answer then goes from $T(p)\,T_A/\Delta t$ to
$$T(p/N)\,\big(T_d + T_A/N\big)/\Delta t, \qquad G = \frac{T(p)\,T_A}{T(p/N)\,(T_d + T_A/N)},$$
where $T(p)$ is the time per step on $p$ ranks. Past the strong-scaling limit, $T(p/N)$ is only a little larger than $T(p)$, so $G$ approaches
$T_A/T_d$ less a little.

A variant (Krasnopolsky 2018) keeps all $N$ members on the same ranks and solves their pressure equations as one multi-right-hand-side
system. That turns $N$ solves' memory traffic (block SpMV) and message latency into one, at $N$ times the bytes per message.

## When it applies (preconditions)
- The quantity sought is a statistical average of a stationary (or ensemble-defined) flow. That is our case: the gates use mean and rms profiles.
- The run is past its strong-scaling limit, so more ranks per member stop paying. In v11.1 ours' strong-mesh efficiency against $10^3$
  ranks is 0.53 at $3\cdot10^4$, 0.28 at $10^5$ and 0.05 at $10^6$; at $10^6$ the step is 66 % latency (`o017-layout-projection-v11-1`, primary row).
- $T_d \ll T_A$. Our window is 15 eddy turnovers. $T_d$ for the channel's largest structures at $\mathrm{Re}_\tau = 395$ is not measured
  here. The bracket 1–3 eddy turnovers is an ASSUMPTION, about 17–50 $\delta/U_b$, since $U_b/u_\tau \approx 16.9$ in our case units.
- The initial spin-up is shared: it is not parallelised. If time-to-solution counts a spin-up from laminar (about 43 eddy turnovers in
  the v9 recipe), the gain at $10^6$ falls to about ×1.17.

## Expected gain and why
It attacks the **serial time dimension** once space is saturated. Every bound shrinks together, because each member runs at $p/N$ ranks, where the step is less latency-bound.
Projected on the v11.1 primary strong row ($T$ in ms: $10^5$ 15.85, $3\cdot10^5$ 10.70, $10^6$ 8.31) with $T_A = 15$:

| total ranks | members × ranks each | $G$ at $T_d$ = 1 / 2 / 3 eddy turnovers |
|---|---|---|
| $10^6$ | 10 × $10^5$ | 3.15 / 2.25 / 1.75 |
| $10^6$ | 33 × $3\cdot10^4$ | 3.04 / 1.80 / 1.28 |
| $10^6$ | 3.3 × $3\cdot10^5$ | 2.12 / 1.79 / 1.55 |
| $10^5$ | 3.3 × $3\cdot10^4$ | 1.53 / 1.29 / 1.12 |
| $10^5$ | 10 × $10^4$ | 1.52 / 1.08 / 0.84 |

These rows are PROJECTED (network ASSUMED, O-002) and none is a claim. The multi-RHS variant is **worse** for us at $10^6$ in the
model. All $N$ members on the same small boxes multiply the per-rank bytes by $N$ at the $10^6$ surface-to-volume ratio:
$8 \times (0.05 + 0.29) \times 8.31 + 0.66 \times 8.31 \approx 28$ ms per 8 member-steps, i.e. 3.5 ms per member-step. Splitting the ranks
gives about 1.8 ms. Its benefit in Krasnopolsky's AMG-BiCGStab is memory traffic per SpMV; our geometric multigrid smooths by
lines with precomputed Thomas factors and has no sparse-matrix products to batch.

**A side benefit that needs no scale:** $N$ independent members give an $(N-1)$-degree-of-freedom $\sigma$ for every gate quantity. That
replaces the one-degree-of-freedom half-window estimate the external re-audit criticised (B2, kept as a proposal; report §9 item 1).

## Costs and risks
- **The metric.** ADR-0005 compares cost per unit of simulated time. Ensembles do not change that; they change time-to-solution at fixed
  accuracy. Claiming them needs an ADR (a time-to-solution metric that counts $T_d$ and the pooled window). For fairness (ADR-0004),
  pimpleFoam gets the same treatment: its projected strong ratio also leaves room for ensembles. So the gain is in absolute time, not
  necessarily in the ratio.
- **Accuracy.** The pooled statistic must pass the same gates. Under-decorrelated members bias $\sigma$ low; that is the main risk, and
  it is measurable (cross-member correlation of $u_\tau(t)$ and of plane averages).
- **Engineering.** Small. Members are independent runs: `MPI_Comm_split` plus a per-member perturbation seed (`run.noise`), with
  statistics pooled offline (`compare.py` over $N$ profile files) or in situ. Restart files multiply by $N$.
- **Branch perturbations:** they must not imprint a correlated mode, for example identical large scales. Krasnopolsky's SuperFri 2018
  paper studies how to generate the states.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| Nek5000 | (paper; code not read) | Makarashvili, Merzari, Obabko, Siegel, Fischer, CPC 219 (2017) 236–245: ensembles of perturbed realisations "potentially [allow] considerable reduction in the time to solution beyond the strong scaling limit for a given accuracy", provided each is "sufficiently de-correlated" (abstract; no numbers in it) |
| Krasnopolsky's solver (SparseLinSol AMG + BiCGStab, multiple RHS) | (paper; code not read) | CPC 229 (2018) 8–19, arXiv 1711.10622: plain channel $\mathrm{Re}_b = 2800$ ($\mathrm{Re}_\tau \approx 177$, 160×140×160) and a cube matrix (2.3–32.7 M cells); abstract: "simulation speedup by a factor of 2 is shown"; transient 500 vs averaging 2500 time units in the channel (claimed) |

## How to measure it in our code
1. **$T_d$ first, the cheapest discriminating probe.** Spin up D1 once, branch 4 members with `run.noise` perturbations of $10^{-6}$, and log $u_\tau(t)$ and the plane-averaged $\overline{u'^2}(y, t)$ at a few $y^+$. $T_d$ is when the cross-member correlation drops below 0.1. This needs np 4 per member on one desktop (lab-4), about the cost of one gate run.
2. If $T_d \le 2$ eddy turnovers: pool $N = 5$ members over $T_A/5$ each, and score the pooled profile with `compare.py` against the
   single-run v9 gates (B.1, B.3b, hold-out). Then report $G$ at desktop scale. There is no strong-scaling-limit gain at np 4; this
   tests the statistics, not the speed.
3. At scale (O-002 cluster): time-to-solution at $10^5$–$10^6$ ranks against one run.

## Used in our solvers
Not used. The v9 confirmation runs are single realisations. The 5-realisation CFL-1.0 ensemble (`c1-r4-r5-realisations`) was an
accuracy probe, not a time-to-solution device.

## References
- G. Makarashvili, E. Merzari, A. Obabko, A. Siegel, P. Fischer, "A performance analysis of ensemble averaging for high fidelity turbulence simulations at the strong scaling limit", Comput. Phys. Commun. 219 (2017) 236–245, doi:10.1016/j.cpc.2017.05.023 (OSTI 1393517).
- B. I. Krasnopolsky, "An approach for accelerating incompressible turbulent flow simulations based on simultaneous modelling of multiple ensembles", Comput. Phys. Commun. 229 (2018) 8–19, arXiv:1711.10622.
- B. I. Krasnopolsky, "Generation of multiple turbulent flow states for the simulations with ensemble averaging", Supercomputing Frontiers and Innovations (2018).
- Offermans et al., "On the strong scaling of the spectral element solver Nek5000 on petascale systems", arXiv:1706.02970 (where the strong-scaling limit sits for Nek5000).
- Contrast: [parallel-in-time-integration](parallel-in-time-integration.md), which parallelises the trajectory and does not work for this flow.
