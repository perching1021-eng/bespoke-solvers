# Sparse W-method for the chemistry ODEs

- **Category:** 3, 2
- **Kind:** technique
- **Evidence level:** sparsity and operation counts computed here from the v2606 mechanism file; OpenFOAM's integrator read in source; speed-ups claimed (papers)
- **Novelty:** established (Rosenbrock, analytical Jacobians); choosing which Jacobian terms to drop for the LU's sake is our design choice
- **Status:** idea, first choice for O-024
- **Predicted gain for counterflow2d:** LU 5.1× fewer operations than dense, and one LU per step instead of one per extrapolation level.
  To be measured at equal error, not equal tolerance

## Idea
Each cell and step integrates 53 species and $T$ over the flow step. An implicit method solves $(I/(\gamma h) - J)k = r$ several times per step.
A **W-method** is a Rosenbrock method whose order conditions hold for any matrix $A \approx J$. So $A$ can be chosen for a cheap LU, and
the error estimate still controls accuracy.

For GRI-Mech 3.0 in concentrations plus $T$ ($N = 54$), with minimum-degree ordering and $T$ last:

| Terms kept in $A$ | non-zeros | after LU fill | LU multiply–subtracts | against dense (51 039) |
|---|---|---|---|---|
| all but the third-body derivatives $\partial M/\partial c_j$ | 1238 (42.5 %) | 1393 | 9 932 | **5.1× fewer** |
| all | 2561 (87.8 %) | 2565 | 34 679 | 1.5× fewer |

The 41 third-body and fall-off reactions depend on every species through $M$, which fills the matrix. Dropping only those derivatives
keeps nearly all of the saving. The pattern is fixed by the mechanism, so ordering and fill are computed once, offline, and the
LU has no pivot search and no index lookups if it is generated or batched.

## When it applies (preconditions)
A fixed mechanism, many cells, and an ODE system of roughly 20 to 200 species. The diagonal shift $1/(\gamma h)$ must keep the unpivoted
LU stable; check the growth factor on flame states.

## Expected gain and why
Attacks flops. What OpenFOAM does today (v2606, read in source):
- `StandardChemistryModel::jacobian` drops the third-body derivatives **and the whole energy row**, and gets the $T$ column by central
  differences (two extra evaluations of all 325 rates). `seulex` itself tolerates an inexact Jacobian, so this costs steps, not consistency.
- `seulex` factorises a dense 55×55 matrix once per extrapolation level, per step.

A generated analytical Jacobian with the energy row should cost less and allow longer steps.

## Costs and risks
W-methods need more stages than Rosenbrock methods for the same order. If the dropped terms are stiff in some cells (recombination at high
pressure), the steps shrink there; at 1 bar this should be mild. Compare against the full Jacobian on the same states.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| OpenFOAM v2606 | `StandardChemistryModel.C:jacobian`, `ODE/ODESolvers/seulex/seulex.C:seul` | dense LU per level; approximate Jacobian |
| pyJac v2 | arXiv 1809.01029 | GRI Jacobian 56.7 % non-zero exact, 49.8 % approximate, in its own state vector |
| DLBFoam + pyJac | arXiv 2105.12070, Sec. 2.3 | claimed, one GRI cell at 1e-10/1e-6: about 10× from the analytical Jacobian, about 10× more from LAPACK |

## How to measure it in our code
One cell, then a batch of states sampled from the settled GRI flame: time per cell against the measured error from a tight-tolerance
reference, for this method and for OpenFOAM's `seulex`. Compare the two curves, never two tolerance settings.

## Used in our solvers
Not yet (O-024).

## References
- Hairer & Wanner, *Solving Ordinary Differential Equations II*, IV.7 (Rosenbrock and W-methods), IV.9 (extrapolation).
- Curtis, Niemeyer & Sung, arXiv 1809.01029. Morev et al., arXiv 2105.12070.
