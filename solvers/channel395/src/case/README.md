# Module: case (channel395 only)

**Status:** implemented (salvaged 2026-12-11, previous attempt) · **Tasks:** T-012, T-015, T-016 (in review) · **ADR:** ADR-0006 (open, T-011)

## Purpose
Everything specific to the channel395 case: the graded grid, the staggered discrete operators, low-storage RK3 + projection,
the constant-flow-rate forcing, the WALE eddy viscosity, running statistics, and the `channel395` main program.

## Interface
| File | What |
|---|---|
| `grid.hpp/.cpp` | the mesh from `tools/make_grid.py` (blockMesh's grading, full precision); weights and delta coefficients |
| `pressure.hpp/.cpp` | the $y$ coefficients $a_j, b_j, c_j$ of $L = DG$; `applyPressureLaplacian` (an independent stencil version the tests check the FFT solver against) |
| `channel.hpp/.cpp` | `chan::Channel`: storage (which face each array holds), `fillGhosts` (wall conditions), `rhs` (convection + full viscous stress), `step` (RK3 substeps), `project`, `updateNut` (WALE) |
| `stats.hpp/.cpp` | per-row sums over $x$, $z$, time; one `MPI_Reduce` when writing `profiles.dat` |
| `main.cpp` | options, initial field (laminar + noise, OpenFOAM's field, restart), logging, timing, restart files |

## Algorithm
[`docs/design/channel395-v0.md`](../../../../docs/design/channel395-v0.md): §2 staggering and walls, §3 operators, §4 RK3 + projection, §7 WALE.

## Performance notes
Per step (3 RK stages): ~10 halo exchanges, 12 all-to-alls (pressure solves), **3 global reductions** (flow rate, once per stage).
On the laptop the convection/stress kernel (`rhs`) takes 40–50% of the step and the pressure solve 25–45%. Measurements: `docs/reports/salvaged-2026-12-11.md`.

## Tests
`tests/test_m3.cpp` (projection, laminar steady state and convergence order, inviscid conservation on a uniform **and** a graded grid
with the case's grading 10.7, layout independence) and
`tests/test_m4.cpp` (WALE vs the textbook formula on a linear field; $\nu_t = 0$ in plane shear; LES layout independence).
`tests/restart_test.sh` (ctest `solver_restart`): 20 steps equal 10 + restart + 10 **bitwise** on 1 and 4 ranks. That needs `p`'s ghosts
exchanged after reading a restart file, and deterministic FFTW plans (`FFTW_ESTIMATE`). Both were added in A-001.
Layout tests can't catch a formula that is wrong identically on every layout: only reference values can (M4 found a real bug that way).

## Open questions
- Writes `timing.txt`/`profiles.dat`; needs `run.json` + the profile CSV contract (O-006).
- $\nu_t = 0$ at walls (OpenFOAM: zero gradient). A small difference, kept on purpose.
- Explicit diffusion may limit $\Delta t$ on refined meshes: implicit wall-normal diffusion if needed (design §9).
