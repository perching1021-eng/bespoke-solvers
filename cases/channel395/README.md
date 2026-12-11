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

## Case facts
Read from the **OpenFOAM v2606** source and tutorial by the previous attempt on 2026-12-11 (`kb/solvers/openfoam.md`, from
`git show c0d11ea:archive/sproj-2026-12/notes/07-channel395-reference-spec.md`). Status **READ** means taken from the files but not yet re-extracted by `extract_spec.sh` in this repo (T-002).
| Item | Value | Status | Source file |
|---|---|---|---|
| tutorial path | `$FOAM_TUTORIALS/incompressible/pimpleFoam/LES/periodicPlaneChannel` in v2606 (renamed from `channel395`; same mesh and settings) | READ | tutorial tree |
| half-height $\delta$ | 1 | READ | `system/blockMeshDict` |
| $L_x \times L_y \times L_z$ | $4 \times 2 \times 2$ | READ | `system/blockMeshDict` |
| cells | $40 \times 50 \times 30 = 60\,000$: two blocks of $40\times25\times30$, each half graded in $y$ with last/first cell ratio 10.7028; $\Delta x = 0.1$, $\Delta z = 2/30$ | READ | `system/blockMeshDict` |
| $\nu$ | $2\times10^{-5}$ | READ | `constant/transportProperties` |
| $U_b$ | 0.1335, via `meanVelocityForce` | READ | `fvOptions` |
| implied $u_\tau$ at $\mathrm{Re}_\tau=395$ | $7.9\times10^{-3}$ | derived | |
| LES model, filter width | WALE, $C_k = 0.094$, $C_w = 0.325$, $\Delta = V^{1/3}$ (`cubeRootVol`) | READ | `constant/turbulenceProperties` |
| schemes | `backward` (Euler on the first step); `Gauss linear` gradient, convection and explicit stress; `Gauss linear corrected` Laplacian | READ | `system/fvSchemes` |
| algorithm | PIMPLE with 1 outer iteration = PISO, 2 pressure correctors, momentum predictor on, `ddtCorr` on, no relaxation | READ | `system/fvSolution` |
| linear solvers | $U$: smoothSolver (symmetric Gauss–Seidel), tol $10^{-5}$; $p$: GAMG, 1st corrector relTol 0.1, `pFinal` tol $10^{-6}$ | READ | `system/fvSolution` |
| $\Delta t$, end time | $\Delta t = 0.2$ fixed; end time 1000 (5000 steps); write every 200 steps | READ | `system/controlDict` |
| initial condition | `0.orig/{U,p,nut}.gz`: a developed, non-uniform field | READ | `0.orig/` |
| pressure reference | `pRefCell 1001`, `pRefValue 0` (after `renumberMesh`) | READ | `system/fvSolution` |

After T-002 the snapshot of all dictionaries lives in `openfoam/spec/`, and this table cites it.

## Contents
| Path | What |
|---|---|
| [openfoam/](openfoam/README.md) | scripts to extract the spec and run baseline benchmarks |
| [reference/](reference/README.md) | Moser–Kim–Mansour DNS profiles (fetch script + provenance) |
| [validate/](validate/README.md) | `compare.py`: any profile CSV vs DNS → error metrics and plots |
