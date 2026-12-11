# Case: channel395

Incompressible LES of fully developed turbulent plane channel flow at $\mathrm{Re}_\tau \approx 395$.

## Physics
Incompressible Navier–Stokes (constant density, $\rho = 1$), driven by a spatially uniform mean
pressure gradient that is adjusted every step to keep the bulk velocity $U_b$ fixed:

$$
\partial_t \mathbf u + \nabla\cdot(\mathbf u \mathbf u) = -\nabla p + \nabla\cdot\big[(\nu + \nu_\text{sgs})(\nabla \mathbf u + \nabla \mathbf u^T)\big] + \Pi(t)\,\hat{\mathbf x},
\qquad \nabla\cdot \mathbf u = 0 .
$$

Domain: $x \in [0, L_x)$ periodic (streamwise), $y \in [0, 2\delta]$ walls (no-slip), $z \in [0, L_z)$ periodic (spanwise).
The target is $\mathrm{Re}_\tau = u_\tau\delta/\nu = 395$, so $u_\tau = 395\,\nu/\delta$.

## Case facts (every row must be VERIFIED from the installed tutorial in T-002)
| Item | Believed value | Status | Source file |
|---|---|---|---|
| tutorial path | `$FOAM_TUTORIALS/incompressible/pimpleFoam/LES/channel395` | UNVERIFIED | |
| half-height $\delta$ | 1 | UNVERIFIED | `system/blockMeshDict` |
| $L_x \times L_y \times L_z$ | $4 \times 2 \times 2$ | UNVERIFIED | `system/blockMeshDict` |
| cells | $40 \times 50 \times 30 = 60\,000$ (two blocks of $40\times25\times30$, graded towards the walls) | UNVERIFIED | `system/blockMeshDict` |
| $\nu$ | $2\times10^{-5}$ | UNVERIFIED | `constant/transportProperties` |
| $U_b$ | 0.1335 (mean-velocity forcing) | UNVERIFIED | `constant/fvOptions` or `system/fvOptions` |
| implied $u_\tau$ at $\mathrm{Re}_\tau=395$ | $7.9\times10^{-3}$ | derived | |
| LES model, filter width | check | UNKNOWN | `constant/turbulenceProperties` |
| schemes | check | UNKNOWN | `system/fvSchemes` |
| PISO/PIMPLE settings, linear solvers, tolerances | check | UNKNOWN | `system/fvSolution` |
| $\Delta t$, end time, averaging | check | UNKNOWN | `system/controlDict` |
| initial condition | perturbed field shipped with the case (check `0/` vs `0.orig/`) | UNKNOWN | |

After T-002 the snapshot of all dictionaries lives in `openfoam/spec/`, and this table cites it.

## Contents
| Path | What |
|---|---|
| [openfoam/](openfoam/README.md) | scripts to extract the spec and run baseline benchmarks |
| [reference/](reference/README.md) | Moser–Kim–Mansour DNS profiles (fetch script + provenance) |
| [validate/](validate/README.md) | `compare.py`: any profile CSV vs DNS → error metrics and plots |
