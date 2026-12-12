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
Re-extracted by `openfoam/extract_spec.sh` from **OpenFOAM v2606** on 2026-12-11 (T-002). The dictionaries are snapshotted in
[`openfoam/spec/`](openfoam/spec/) (`SUMMARY.txt` has the version and `checkMesh` numbers). **VERIFIED** means "read in `spec/`". **VERIFIED (default)** means the
setting is not in the dictionaries, so the solver default applies, and the default was read in the v2606 source (path given).
| Item | Value | Status | Source |
|---|---|---|---|
| tutorial path | `$FOAM_TUTORIALS/incompressible/pimpleFoam/LES/periodicPlaneChannel` (v2606 name of `channel395`) | VERIFIED | `spec/SUMMARY.txt` |
| half-height $\delta$ | 1 | VERIFIED | `spec/system/blockMeshDict` |
| $L_x \times L_y \times L_z$ | $4 \times 2 \times 2$ | VERIFIED | `spec/system/blockMeshDict`; `checkMesh` bounding box (0 0 0) (4 2 2) |
| cells | $40 \times 50 \times 30 = 60\,000$: two blocks of $40\times25\times30$, `simpleGrading (1 10.7028 1)` and `(1 -10.7028 1)` (last/first cell ratio 10.7028 towards the centre); $\Delta x = 0.1$, $\Delta z = 2/30$; walls `bottomWall`, `topWall`; 4 cyclic pairs (`sides*`, `inout*`, per block) | VERIFIED | `spec/system/blockMeshDict`; `checkMesh`: 60000 cells, 10 patches, max aspect ratio 10.42, non-orthogonality 0 |
| $\nu$ | $2\times10^{-5}$ | VERIFIED | `spec/constant/transportProperties` |
| $U_b$ and forcing | 0.1335, `meanVelocityForce` on `U`, all cells | VERIFIED | `spec/constant/fvOptions` (the `Ubar` in `transportProperties` is not read by the forcing) |
| implied $u_\tau$ at $\mathrm{Re}_\tau=395$ | $7.9\times10^{-3}$ | derived | |
| LES model, filter width | WALE, `delta cubeRootVol` with `deltaCoeff 1` ($\Delta = V^{1/3}$) | VERIFIED | `spec/constant/turbulenceProperties` |
| WALE coefficients | $C_k = 0.094$, $C_w = 0.325$ | VERIFIED (default) | `src/TurbulenceModels/turbulenceModels/LES/WALE/WALE.C` (`getOrAddToDict`) |
| time scheme | `backward`; Euler on the first step (`deltaT0_()` is huge while `timeIndex() < 2`) | VERIFIED | `spec/system/fvSchemes`; `src/finiteVolume/finiteVolume/ddtSchemes/backwardDdtScheme/backwardDdtScheme.C:64` |
| space schemes | `Gauss linear` gradient, `div(phi,U)` and `div((nuEff*dev2(T(grad(U)))))`; `Gauss linear corrected` Laplacian; `linear` interpolation; `corrected` snGrad | VERIFIED | `spec/system/fvSchemes` |
| algorithm | PIMPLE, `nOuterCorrectors 1` (= PISO), `nCorrectors 2`, `nNonOrthogonalCorrectors 0`; no `relaxationFactors` | VERIFIED | `spec/system/fvSolution` |
| momentum predictor, `ddtCorr` | both on | VERIFIED (default) | `momentumPredictor`: `solutionControl.C:49` (`getOrDefault(..., true)`); `ddtCorr`: `applications/solvers/incompressible/pimpleFoam/pEqn.H`, `ddtPhiCoeff` $-1$ (automatic) in `ddtScheme.H` |
| linear solvers | `p`: GAMG (GaussSeidel smoother), `tolerance 0`, `relTol 0.1`; `pFinal` (last corrector): GAMG (DICGaussSeidel), `tolerance 1e-6`, `relTol 0`; `U`: smoothSolver, symGaussSeidel, `tolerance 1e-5`, `relTol 0.1`; `UFinal`: `relTol 0` (used, since the single outer iteration is the final one) | VERIFIED | `spec/system/fvSolution` |
| pressure reference | `pRefCell 1001`, `pRefValue 0` (cell index of the **renumbered** mesh) | VERIFIED | `spec/system/fvSolution` |
| $\Delta t$, end time, output | $\Delta t = 0.2$ fixed; `endTime 1000` (5000 steps); write every 200 steps, ASCII | VERIFIED | `spec/system/controlDict` |
| statistics | `fieldAverage` of `U` and `p` (mean + prime2Mean), `base time`, **from the start of the run** (no `timeStart`); `postChannel` after the run | VERIFIED | `spec/system/controlDict`, `spec/Allrun` |
| decomposition | 4 subdomains, `simple`, `n (1 2 2)` (no `scotch` needed) | VERIFIED | `spec/system/decomposeParDict` |
| run sequence | `restore0Dir`, `blockMesh`, `renumberMesh -overwrite -constant`, `checkMesh`, `decomposePar -cellDist`, `pimpleFoam` (parallel), `reconstructPar`, `postChannel` | VERIFIED | `spec/Allrun` |
| wall boundary conditions | `U`: `fixedValue (0 0 0)`; `p`: `zeroGradient`; `nut`: **`zeroGradient`**, so the wall face carries the first cell's $\nu_t$ (WALE makes it $\approx 10^{-4}\nu$ there, O-007); periodic directions `cyclic` | VERIFIED | `spec/0.orig-boundaries.txt` |
| initial condition | `0.orig/{U,p,nut,k,B,nuTilda}.gz`; `U`, `p`, `nut`, `k` are non-uniform lists of 60000 values **in blockMesh cell order** (a developed profile in that order). **The stock `Allrun` scrambles them:** `renumberMesh -overwrite -constant` reorders the mesh but not the `0/` fields, so `pimpleFoam` starts from a cell-permuted field (mean $u$ flat at about 0.11, also at the wall) | VERIFIED (T-002 run) | `spec/initial-fields.txt`; run record `runs/2026-12-11-aniruddh-t002-of-stock-full` |

`spec/` is the reference for everything above; cite it, not this table, when they disagree.

## Hold-out cases and resolution policy (O-001)
ADR-0007 scores the same solver, with nothing retuned, at $\mathrm{Re}_\tau = 590$ (required) and 180 (optional) against the same
absolute bar. Their grids and flow rates are **derived** from the 395 run by a fixed rule, `grid_policy.py`, never tuned
(`python3 grid_policy.py --self-test` checks that the 395 grids follow from it):

- **Box:** $L_x \times L_y \times L_z = 4\delta \times 2\delta \times 2\delta$ at every $\mathrm{Re}_\tau$ (the tutorial's box).
- **Wall units** use the nominal $\mathrm{Re}_\tau$ (180, 395, 590), like `compare.py`, `spec.json` and `score.py` (ADR-0003).
- **$x$, $z$:** the 395 grid's $\Delta x^+$ and $\Delta z^+$ are kept: $n = \mathrm{Re}_\tau L/\Delta^+$, rounded to the nearest
  $2^a3^b5^c$ (FFT sizes).
- **$y$:** two halves with blockMesh's geometric grading. The last/first ratio is $R = 10.7028$ at every $\mathrm{Re}_\tau$
  (`grid.y_ratio` is not an allowed hold-out key). The 395 grid's first-cell height in wall units is kept, so with $R$ fixed the
  centre cell's $\Delta y^+$ is kept too. Cells per half = the nearest integer to the exact solution.
- **Flow rate:** $U_b = U_b^+\,\mathrm{Re}_\tau^\mathrm{DNS}\,\nu/\delta$ with $\nu = 2\times10^{-5}$, where $U_b^+$ integrates the DNS
  mean profile. The hold-outs therefore run at the DNS's own bulk Reynolds number ($2\delta U_b/\nu$ = 5585 and 21907; MKM give ≈ 5600
  and ≈ 21950).

Grids, with the policy taken from each candidate 395 grid (first cell $\Delta y^+ \approx 3.8$, centre $\Delta y^+ \approx 41$):

| 395 grid it comes from | $\mathrm{Re}_\tau$ 180 | 395 | 590 | $\Delta x^+$, $\Delta z^+$ |
|---|---|---|---|---|
| stock 40×50×30 | 18×22×15 (5.9k) | 40×50×30 (60k) | 60×76×45 (205k) | 39.5, 26.3 |
| 2× $z$, 40×50×60 (A-008) | 18×22×27 (10.7k) | 40×50×60 (120k) | 60×76×90 (410k) | 39.5, 13.2 |

| $\mathrm{Re}_\tau$ | DNS $\mathrm{Re}_\tau$ | $U_b^+$ | `case.Ubulk` | data |
|---|---|---|---|---|
| 180 | 178.12 | 15.679 | 0.05585 | `reference/data-180/` |
| 395 | 392.24 | 17.545 | **0.1335** (the tutorial's; the DNS's would be 0.13764) | `reference/data/` |
| 590 | 587.19 | 18.654 | 0.21907 | `reference/data-590/` |

A hold-out uses the row of the 395 grid that is scored. Its config differs from the 395 run only in `grid.nx/ny/nz`, `case.Ubulk`,
`case.re_tau_target` and the `time.*`, `stats.*`, `io.*`, `run.*` keys, all in `spec.json`'s `allowed_config_keys`. So the spec
needs no change. The time step is the same rule: `time.cfl = 1.0` (A-007). Example: `python3 grid_policy.py --re 590 --nz395 60`
prints the `make_grid.py` and `--set` lines.

**The 395 case runs below the DNS's flow rate.** The tutorial's $U_b = 0.1335$ gives $2\delta U_b/\nu = 13350$, 3.0 % below the 395
DNS's 13764. Interpolating $\mathrm{Re}_\tau(\mathrm{Re}_b)$ log-log between the DNS points (local exponent 0.868), a perfect
simulation of this case would reach $\mathrm{Re}_\tau \approx 382$, not 392. That is an estimate from three DNS points, not a
measurement. The gate is unaffected because both codes run the same case. When reading $\mathrm{Re}_\tau$ errors, though, our
≈ 390 is ≈ 2 % *above* the expected value, and pimpleFoam's 345 is ≈ 10 % below it.

## Contents
| Path | What |
|---|---|
| [openfoam/](openfoam/README.md) | scripts to extract the spec and run baseline benchmarks |
| [reference/](reference/README.md) | Moser–Kim–Mansour DNS profiles at 395 and the hold-outs 590, 180 (fetch script + provenance) |
| `grid_policy.py` | the resolution policy: grid and `case.Ubulk` for any $\mathrm{Re}_\tau$, derived from the 395 grid (O-001) |
| [validate/](validate/README.md) | `compare.py`: any profile CSV vs DNS → error metrics and plots |
