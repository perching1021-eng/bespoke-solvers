# Fourth-order, fully conservative staggered differences in the periodic directions

- **Category:** 1, 3
- **Kind:** technique
- **Evidence level:** claimed (Morinishi, Lund, Vasilyev & Moin 1998; full text not read)
- **Novelty:** established
- **Status:** idea (waiting for A-008)
- **Predicted gain for channel395:** accuracy per grid point.
  - ADR-0005 counts grid size fairly, so reaching the ADR-0007 bar on fewer cells is a direct speedup at every scale.
  - O-007 found a gate risk: our $\varepsilon_{w'^+}$ is 0.20–0.21 against pimpleFoam's 0.148 on the stock mesh.
  - If the alternative is 2–4× more cells in $x$–$z$ (A-008 measures that), a scheme that meets the bar on the stock mesh saves 50–75 %
    of time-to-solution, minus its own extra cost per cell.

## Idea
Our convection and viscous terms are second-order central on the staggered grid in all directions. Morinishi et al. (1998) derive
staggered higher-order schemes that conserve mass, momentum and kinetic energy at once, and apply them to LES of channel flow.

Use the fourth-order version **only in $x$ and $z$**. The mesh is uniform there, so the conservation properties hold exactly. Keep the
second-order scheme in the graded $y$: Vasilyev (1998) shows that the fourth-order generalisation loses conservation on non-uniform
meshes.

Spanwise and streamwise resolution are what limit $w'$ and $u'$ at $\Delta x^+ \approx 40$, $\Delta z^+ \approx 26$.

## When it applies (preconditions)
- Uniform periodic directions (ours).
- An FFT-based pressure solver. The fourth-order divergence and gradient in $x$, $z$ are still diagonalised by the FFT. Only the
  eigenvalues change, to the modified wavenumbers of the fourth-order $D$ and $G$. **The Poisson solve costs nothing extra**, and the
  projection stays exact ($L = DG$).
- Accuracy is limited by the $x$–$z$ discretisation, not by the SGS model or by $y$. A-008 tells which: if refining $z$ fixes $w'$, the
  discretisation is the culprit.

## Expected gain and why
- A fourth-order stencil has a much smaller dispersion error at the resolved scales than the second-order one: the same accuracy with
  roughly 1.5–2× fewer points per direction for the well-resolved range.
- Cost per cell: convection in $x$, $z$ needs about 2× the flops and reads, the halo width grows from 1 to 2 (larger halo messages), and
  the Poisson solve and the transposes are unchanged.
- At the target scale the transposes dominate. So a 2× cheaper mesh in $x$–$z$ (fewer cells in all-to-alls) is worth far more than the
  extra stencil flops.

## Costs and risks
- Medium–high effort:
  - new operators with wider stencils, ghost width 2;
  - the energy-conservation test (A-001's inviscid test) must still give the factor 8;
  - the SGS stress divergence needs consistent operators.
- On a mesh this coarse the LES model and the numerics interact. A higher-order scheme can make some statistics *worse* (less numerical
  dissipation, so more energy at the grid scale). It must be judged against the bar, not on theory.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| Morinishi et al. 1998 | paper | fully conservative 4th-order staggered schemes; LES of channel flow on a non-uniform mesh |
| Vasilyev 1998 | CTR Annual Research Briefs | fourth order on non-uniform meshes loses conservation; mesh-symmetry-preserving extension |

## How to measure it in our code
After A-008:
1. If refining $x$–$z$ closes the $w'$ gap, implement 4th order in $x$, $z$ behind a config switch (`numerics.order_xz = 2|4`).
2. Check the energy test, the laminar test and the Taylor–Green convergence order.
3. Run on the stock mesh and compare all five $\varepsilon_q$ with the OpenFOAM bar.
4. Compare its cost per eddy turnover with the refined second-order mesh.

## Used in our solvers
Not used (second order everywhere, `Channel::rhs`).

## References
- Y. Morinishi, T. S. Lund, O. V. Vasilyev, P. Moin (1998), "Fully conservative higher order finite difference schemes for
  incompressible flow", *J. Comput. Phys.* 143, 90–124.
- O. V. Vasilyev (1998), "High order finite difference schemes on non-uniform meshes with good conservation properties", CTR Annual
  Research Briefs (web.stanford.edu/group/ctr/ResBriefs98/vasilyev.pdf).
