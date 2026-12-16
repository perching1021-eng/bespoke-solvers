# ADR-0006: Numerics of bespoke solver v0

- **Status:** Accepted, as built (2026-12-14, orch's approval on the PR that adds this line; ADR-0008 rule 1): the implemented candidate,
  with ADR-0009's layout and multigrid for scale. Closes T-011. Was "Open. To be decided in T-011, after the accuracy bar (T-004) and
  surveys (T-006, T-007, T-009, T-010)"; T-007, T-009 and T-010 were postponed by Aniruddh on 2026-12-14.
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

## Decision (as built, 2026-12-14)
The implemented candidate was accepted in practice: every scorecard (v2–v8) ran it, and the ADR-0007 gates it was missing in the table
above have all been run since. One row changed for scale, by ADR-0009 (accepted 2026-12-12). This records the numerics as built:

| Axis | As built |
|---|---|
| Discretisation | (a) as above: 2nd-order staggered (MAC) FD, energy-conserving convection, full viscous stress tensor |
| Pressure–velocity | as above: incremental projection, one Poisson solve per RK stage |
| Poisson | FFT in $x,z$ + Thomas in $y$ stays the default (`poisson.solver=fft`) and the reference in tests. The scorecards and projections use the halo-only geometric multigrid (ADR-0009 and its amendment 2): 2 fixed V(2,1) cycles per solve, zero guess, mixed precision; the first cycle's correction kept in FP32 (A-053) and FP64 levels where FP32 would lose the $x$-$z$ shift (A-054), both default on and bitwise on the scorecard meshes |
| Time | low-storage RK3 (Spalart–Moser–Rogers), fully explicit; the scorecards run CFL-adaptive at CFL 1.0 (A-006, A-007; time-converged, ADR-0003's admissibility test) |
| SGS | as above: WALE in OpenFOAM's $k$-form, $\nu_t = 0$ at walls |
| Decomposition | $x$-pencils for the FFT path; $p_x \times 1 \times p_z$ for the multigrid (ADR-0009), with the process grid chosen by modelled cost (`run.dims auto`, A-028) and node-aware placement (A-038) |
| Resolution | not OpenFOAM's mesh: the cheapest mesh that passes every gate, counted by ADR-0005. 60×76×90 per box (v2–v6), 40×50×48 (v7), and 60×50×48 for the headline (v8; 2.40× pimpleFoam's cells) |
| Kernels | `momentum.reciprocal` on by default (A-049, PR #175). `projection.reciprocal`, `momentum.tendency_fp32` and `momentum.fused_stage` on by default since 2026-12-16 (A-050, A-046, A-051; Aniruddh's decision, A-071, PR #213); each `=false` restores the path before |

**Evidence:** the CLAIMABLE scorecards v2–v8 (headline `scorecard-v8-ofhyg`), and the module READMEs under `solvers/channel395/src/`.

**What would make us revisit it:**
- the cluster's measured network (O-002), against the projection's ASSUMED one;
- Prof. Konduri's answer on the wall units for the fluctuations (ADR-0003; T-020 §8), which could change the cheapest passing mesh;
- hybrid MPI + threads, not tried (T-020 §9);
- a wall-normal implicit (IMEX) scheme, if a viscous step limit ever binds before the CFL limit.
