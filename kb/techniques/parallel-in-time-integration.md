# Parallel-in-time integration (Parareal, PFASST, MGRIT) for turbulent LES

- **Category:** 3, 5
- **Kind:** anti-pattern (for this problem)
- **Evidence level:** claimed (Steiner et al. 2015; Lunet et al. 2018; Guzik et al. 2023)
- **Novelty:** recent for turbulence (established for diffusive problems)
- **Status:** rejected (dead end for channel395): convergence degrades as convection dominates, and the one MGRIT study of turbulence finds it not competitive with sequential time stepping
- **Predicted gain for channel395:** none expected. The bound it would attack, the serial time dimension past the strong-scaling limit
  (v11.1: ours' strong-mesh step at $10^6$ ranks is 66 % latency, 5 % efficiency against $10^3$), is better attacked by
  [ensemble-averaging](ensemble-averaging.md)

## Idea
Split the time interval across groups of ranks. A cheap coarse propagator $\mathcal G$ (larger $\Delta t$, coarser mesh) predicts every slice's
initial state serially. An accurate fine propagator $\mathcal F$ runs all slices in parallel. The Parareal iteration
$u_{n+1}^{k+1} = \mathcal G(u_n^{k+1}) + \mathcal F(u_n^k) - \mathcal G(u_n^k)$ corrects them. MGRIT and PFASST are multilevel relatives of this.
The speedup is bounded by (slices) / (iterations), so it needs convergence in very few iterations.

## When it applies (preconditions)
- A propagator whose coarse version tracks the fine one: diffusive or dissipative dynamics, where the Jacobian's eigenvalues have large negative real parts.
- **Fails when** eigenvalues are dominated by imaginary parts (advection) or trajectories diverge exponentially (chaos). Turbulent channel
  flow at $\mathrm{Re}_\tau = 395$ is both: the coarse and fine trajectories decorrelate within a few eddy turnovers. The iteration must
  then run to about as many iterations as slices before the trajectory converges, which removes the speedup.

## Expected gain and why
None for a converged trajectory. Lunet et al. (2018) report that **one** Parareal iteration with spatial coarsening reproduces the main
statistics of decaying homogeneous turbulence. That is a statistics-level claim, not trajectory convergence. Its gain is bounded by $T(p)/\big(T(p/K)\,\text{cost}(\mathcal G)\big)$,
and it needs a coarse LES that is itself accurate enough, which is the hard part on our gate (B.3b is a refinement test). For statistics, ensembles get the same parallelism without the coarse-propagator risk.

## Costs and risks
High effort (a second propagator, slice management, memory for every slice's state), and the accuracy risk is the whole gate. The one
turbulence MGRIT study (Guzik et al. 2023, Taylor–Green and a double shear layer, implicit LES) concludes that "current performance results
from parallelizing the temporal domain are not competitive with those from sequential-in-time methods".

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| XBraid (MGRIT) | (paper; code not read) | Guzik, Christopher, Walters, Gao, Schroder, Falgout, Comput. Fluids 261 (2023) 105910 |
| Hybrid (Lunet et al.) | (paper; code not read) | Comput. Visual. Sci. 19 (2018) 31–44: Parareal with explicit integrators and spatial coarsening, decaying HIT |
| driven cavity (Steiner et al.) | (paper) | ENUMATH 2013, LNCSE 103 (2015), arXiv:1311.4588: convergence degrades as viscosity drops; dominant imaginary eigenvalues hurt |

## How to measure it in our code
Not planned. If a statistics-only variant is ever revisited (one iteration and a coarse LES), the test is the gate on the pooled
statistic against a single run. Compare it with [ensemble-averaging](ensemble-averaging.md) at the same rank count first.

## Used in our solvers
No.

## References
- J. Steiner, D. Ruprecht, R. Speck, R. Krause, "Convergence of Parareal for the Navier–Stokes equations depending on the Reynolds number", ENUMATH 2013, LNCSE 103 (2015), arXiv:1311.4588.
- T. Lunet, J. Bodart, S. Gratton, X. Vasseur, "Time-parallel simulation of the decay of homogeneous turbulence using Parareal with spatial coarsening", Comput. Visual. Sci. 19 (2018) 31–44, doi:10.1007/s00791-018-0295-0.
- S. Guzik et al., "On the use of a multigrid-reduction-in-time algorithm for multiscale convergence of turbulence simulations", Comput. Fluids 261 (2023) 105910, doi:10.1016/j.compfluid.2023.105910.
