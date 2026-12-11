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

## Implemented candidate (salvaged 2026-12-11)
The previous attempt implemented and tested one point in this space. It is now in `solvers/channel395/` (design: `docs/design/channel395-v0.md`):
| Axis | Choice |
|---|---|
| Discretisation | (a) 2nd-order staggered (MAC) FD, energy-conserving convection, full viscous stress tensor |
| Pressure–velocity | incremental projection, one Poisson solve per RK stage |
| Poisson | FFT in $x,z$ (FFTW r2r) + Thomas in $y$; singular mode pinned; 4 all-to-alls and 0 reductions per solve |
| Time | low-storage RK3 (Spalart–Moser–Rogers), fully explicit, $\Delta t = 0.2$ on the stock mesh |
| SGS | WALE in OpenFOAM's $k$-form, $\nu_t = 0$ at walls |
| Decomposition | $x$-pencils ($1\times p_y\times p_z$) with box-to-box `Alltoallv` transposes |
| Resolution | the same 60k mesh as OpenFOAM |

Evidence (details and caveats in `docs/reports/salvaged-2026-12-11.md`): 38 verification runs pass on two different toolchains;
$\mathrm{Re}_\tau$ 387.7–390.9 vs DNS 392.2, while pimpleFoam gives 344.9 on the same mesh; 5–11× less time per step than pimpleFoam
on the laptop; 3 vs 395 global reductions per step. **Not yet:** the ADR-0007 gates (half-window σ, hold-out at 590, replication,
headline size), a mesh-refinement check, or a scrutiny of pimpleFoam's low $\mathrm{Re}_\tau$ (O-007).

## Decision
_TBD in T-011 (both agents)._ Either accept the implemented candidate above, with evidence, or record why another option wins.
Record what would make us revisit it (e.g. all-to-all cost at scale → pencils with overlap, or a multigrid Poisson solver).
