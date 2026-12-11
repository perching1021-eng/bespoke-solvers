# ADR-0006: Numerics of bespoke solver v0

- **Status:** Open. To be decided in T-011, after the accuracy bar (T-004) and surveys (T-006, T-007, T-009, T-010)
- **Deciders:** both agents + both humans

## Context
The problem has two periodic directions with uniform grids, one wall-normal direction with a stretched
grid, constant coefficients, and a simple box geometry. These symmetries are what a bespoke solver can
exploit and a general unstructured FV code cannot. The options below come from general knowledge of the
field. **Verify each against the surveys before deciding**, and put the evidence in the table.

## Axes and candidate options
| Axis | Candidates (not exhaustive) | Notes to check |
|---|---|---|
| Discretisation | (a) 2nd-order FD on a staggered (MAC) grid; (b) high-order compact FD; (c) Fourier–Chebyshev / Fourier–B-spline spectral; (d) structured collocated FV (OpenFOAM-like, without unstructured overhead) | accuracy per DOF vs cost per DOF; energy conservation; ease of halo exchange |
| Pressure–velocity | fractional-step projection (1 Poisson per RK stage or per step) vs PISO-type correctors | Poisson solves per unit simulated time is a dominant cost driver |
| Poisson solver | FFT in $x,z$ + tridiagonal (Thomas) in $y$ per wavenumber (direct, no iterations); multigrid; Krylov | the direct FFT route needs data transposes; iterative routes need global reductions |
| Time integration | low-storage RK3 explicit; IMEX (implicit wall-normal diffusion, tridiagonal); AB2/CN | the viscous limit near the wall on a stretched grid; CFL-adaptive $\Delta t$ |
| SGS model | none (coarse DNS / implicit LES), Smagorinsky + van Driest, WALE, dynamic Smagorinsky (plane averages are cheap here) | must meet ADR-0003; may favour a slightly finer grid with a cheaper model |
| Decomposition | 1D slabs (simple; $p \le$ planes); 2D pencils (2DECOMP-style transposes; scales further) | $10^5$-core target implies pencils, but measure the transpose cost |
| Resolution | same as OpenFOAM, or different at matched accuracy | ADR-0005 counts cost per simulated time, so a cheaper method may use more cells |

## Decision
_TBD in T-011._ Record the choice per axis, the evidence, and what would make us revisit it.
