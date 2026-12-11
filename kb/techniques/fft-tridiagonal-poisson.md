# FFT + tridiagonal direct Poisson solve (two periodic directions)

- **Category:** 1 (exploit structure), 2 (linear solvers)
- **Kind:** technique
- **Evidence level:** claimed (standard textbook method). Verify against CaNS/AFiD source in T-007. *This card is also the format example for new cards.*

## Idea
For $\nabla^2 p = f$ on a grid that is uniform and periodic in $x$ and $z$, a discrete Fourier transform in
$x$ and $z$ diagonalises those parts of the discrete Laplacian. Each wavenumber pair $(k_x, k_z)$ then gives an
independent 1D problem in $y$:

$$
\left(\frac{\delta^2}{\delta y^2} - \tilde k_x^2 - \tilde k_z^2\right)\hat p_{k_x k_z}(y) = \hat f_{k_x k_z}(y),
$$

where, for the 2nd-order central stencil, the *modified wavenumber* is
$\tilde k_x^2 = \frac{4}{\Delta x^2}\sin^2\!\left(\frac{k_x \Delta x}{2}\right)$ (and likewise for $z$).
On a 3-point stencil in $y$ (even on a stretched grid) each 1D problem is tridiagonal and is solved
exactly by the Thomas algorithm in $O(N_y)$. The total cost is $O(N \log N)$, with no iterations and no
residual tolerance. The mode $(0,0)$ with Neumann walls is singular, so fix the gauge (e.g. set its mean to zero).

## When it applies
- Two directions periodic (or with homogeneous Neumann/Dirichlet, using cosine/sine transforms), with uniform spacing in those directions.
- Constant-coefficient Laplacian (incompressible, constant density).
- A box geometry. Not applicable to general unstructured meshes, which is exactly what OpenFOAM must support.

## Expected gain and why
It replaces an iterative solve (many sweeps, $\ge 2$ global reductions per Krylov iteration, tolerance-dependent)
with a fixed-cost direct solve. On the pressure step this can be a large factor. Measure it against OpenFOAM's
pressure-solve share (T-005).

## Costs and risks
- In parallel, the FFT needs the periodic direction local to each rank, so **all-to-all transposes** (pencil decomposition) are required. At very large $p$ the transposes become latency-bound, and that is the main scaling risk.
- It ties the grid to uniform spacing in $x$ and $z$, which is fine for a channel.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| CaNS | _to fill (T-007)_ | |
| AFiD | _to fill (T-007)_ | |

## How to measure it in our code
Timers `poisson` and `transpose` (performance-methodology §7). Compare the cost per step against OpenFOAM's
`p` solve time from T-005, at the same core count.

## Used in our solvers
_Pending ADR-0006._

## References
- Standard treatment in CFD texts on spectral/finite-difference Poisson solvers. Add the specific references found during T-007.
