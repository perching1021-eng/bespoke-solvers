# Distributed wall-normal tridiagonal solve (PCR) instead of transposing to y-pencils

- **Category:** 2, 5
- **Kind:** technique
- **Evidence level:** claimed (paper)
- **Novelty:** recent (Diez Sanhueza, Peeters & Costa 2025, in the CaNS lineage)
- **Status:** idea
- **Predicted gain for channel395:** communication (all-to-all volume and partner count) in the pressure solve. It removes the 2 transposes per solve (6 per
  step) into and out of y-pencils; the paper claims about 2x on the Poisson solver at scale with 2D decompositions. At laptop scale (2-4 ranks, one node)
  the transposes are cheap, so the gain is small; it shows at $10^3$+ ranks, where the all-to-alls dominate. The transpose share of our `poisson` timer
  (32 % of a step at 2 ranks, run record `runs/2026-12-11-aniruddh-o006-halves-new-scheme`) is **not measured yet**: there is no `transpose` timer.

## Idea
FFT-based channel solvers (CaNS, AFiD, ours) diagonalise the Poisson operator in the periodic directions $x$, $z$, leaving one tridiagonal system in $y$ per
wavenumber pair. The usual way is to transpose so each rank owns whole $y$ lines, run Thomas, and transpose back. Instead, keep the $y$-distribution and
solve each system with **parallel cyclic reduction (PCR)**, or with a hybrid: local Thomas-style reduction to a small interface system per rank, then PCR
across the $P_y$ ranks, then local back-substitution. The interface exchange is $O(\log_2 P_y)$ small messages per batch of systems, not an all-to-all.
The coefficients depend only on the grid and the wavenumbers, so the reduction coefficients can be precomputed once (the paper's pre-processing step).

## When it applies (preconditions)
Banded (tridiagonal) systems along a distributed direction, many independent systems (one per $(k_x, k_z)$) to batch. The coefficients are constant in time.
Both hold for channel395 (stretched $y$, fixed grid, fixed $\Delta t$).

## Expected gain and why
It replaces 2 of the 4 all-to-alls per solve with $\log_2 P_y$ neighbour exchanges of $O(n_x n_z / P)$ doubles each. The volume falls from $O(N/P)$ to
$O(N/(P\,n_y)\cdot\log P_y)$. Extra flops: PCR costs about $2\log_2 P_y$ times Thomas on the interface system only, which is negligible.

## Costs and risks
Medium effort: a new solver path, plus tests against the current Thomas path (it should agree to round-off). The FFT layout must keep $y$ distributed while
$x$ and $z$ are transformed, so the remaining transposes change shape. Accuracy risk: none in exact arithmetic (a direct solve); PCR's round-off is slightly
different. Interacts with the process-grid choice ([process-grid-autotune](process-grid-autotune.md)).

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| CaNS (Diez Sanhueza et al. variant) | not read yet | T-007 survey should trace it |

## How to measure it in our code
Add a `transpose` timer first (methodology §7 name). Then: `poisson` and `transpose` per step at 4 ranks (laptop) and the `--mpicount` all-to-all bytes;
project with `bench/model/project.py` to $10^3$–$10^5$ ranks, before and after.

## Used in our solvers
Not yet.

## References
- R. Diez Sanhueza, J. Peeters, P. Costa, "A pencil-distributed finite-difference solver for extreme-scale calculations of turbulent wall flows at high
  Reynolds number", Comput. Phys. Commun. 316 (2025) 109811; arXiv:2502.06296.
- P. Costa, "A FFT-based finite-difference solver for massively-parallel direct numerical simulations of turbulent flows", Comput. Math. Appl. 76 (2018); arXiv:1802.10323.
