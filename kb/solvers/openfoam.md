# OpenFOAM (openfoam.com v2606): what pimpleFoam computes for channel395

- **Version studied:** ESI v2606, built from source on Aniruddh's laptop (`~/OpenFOAM/OpenFOAM-v2606`)
- **Surveyed by:** previous attempt, 2026-12-11 (`git show c0d11ea:archive/sproj-2026-12/notes/07-channel395-reference-spec.md`), salvaged here for **T-006**
- **Evidence level:** every formula was read from the v2606 source; the file is named with each item. Not re-verified in this repo yet.
  The communication counts at the end were **measured** with an MPI call counter.
- **Note:** originally written as a contract for *copying* pimpleFoam (since superseded by the channel-optimised design). It stays
  the precise description of the baseline: what each step costs and where the global reductions come from.

## 1. The case
In v2606 the tutorial is `tutorials/incompressible/pimpleFoam/LES/periodicPlaneChannel` (the classic name was `channel395`).

| item | value |
|---|---|
| domain | $x \in [0,4]$ (streamwise), $y \in [0,2]$ (wall-normal), $z \in [0,2]$ (spanwise); half-height $h = 1$ |
| boundaries | periodic (`cyclic`) in $x$ and $z$; no-slip walls at $y = 0$ and $y = 2$ |
| mesh | two blocks of $40 \times 25 \times 30$ → $40 \times 50 \times 30 = 60\,000$ cells. Uniform in $x$ ($\Delta x = 0.1$) and $z$ ($\Delta z = 2/30$). In $y$, each half is geometrically graded: last cell / first cell $= 10.7028$, so cells are fine at the walls and coarse at the centre |
| fluid | $\nu = 2\times10^{-5}$ |
| forcing | `meanVelocityForce`: hold the bulk velocity at $U_{\text{bar}} = 0.1335$ in $x$ |
| time | $\Delta t = 0.2$ fixed, end time $1000$ (5000 steps), write every 200 steps |
| LES model | WALE, $C_k = 0.094$, $C_w = 0.325$, $\Delta = V^{1/3}$ (`cubeRootVol`) |
| schemes | `backward` in time; `Gauss linear` for gradient, convection and the explicit stress term; `Gauss linear corrected` Laplacian (the mesh is orthogonal, so "corrected" adds nothing) |
| algorithm | PIMPLE with 1 outer iteration = **PISO** with 2 pressure corrections, momentum predictor on, `ddtCorr` on, no relaxation (no `relaxationFactors` in `fvSolution`, and `fvMatrix::relax()` does nothing without them) |
| linear solvers | $U$: `smoothSolver` (symmetric Gauss–Seidel), tolerance $10^{-5}$, relTol 0 (the single outer iteration is the final one, so `UFinal` applies). $p$: GAMG; 1st correction tolerance 0 with relTol 0.1, 2nd (`pFinal`) tolerance $10^{-6}$, relTol 0 |
| pressure reference | `pRefCell 1001`, `pRefValue 0` (cell 1001 **in OpenFOAM's cell numbering after `renumberMesh`**; found from the cell centres) |
| initial fields | `0.orig/{U,p,nut}.gz`: non-uniform, a developed field **in blockMesh cell order**. $\nu_t$ is recomputed before the first step. **Pitfall (T-002):** the stock `Allrun` runs `renumberMesh -overwrite -constant`, which renumbers the mesh but not `0/`, so `pimpleFoam` starts from a cell-scrambled field (mean $u$ flat at about 0.11; step-1 forcing gradient 0.11, about 1800× steady). `renumberMesh -overwrite` (no `-constant`) renumbers both. Check: `cases/channel395/openfoam/check_initial_order.py` |

Derived: $Re_b = U_{\text{bar}} h/\nu = 6675$; the target $Re_\tau = u_\tau h/\nu = 395$ means $u_\tau \approx 0.0079$.

**Boundary conditions:** $U = 0$ at walls (`fixedValue`). $p$: `zeroGradient` at walls, so the wall-face value of $p$ is the adjacent cell value. $\nu_t$: `zeroGradient` at walls (the wall value is the adjacent cell's $\nu_t$; *not* zero).

## 2. Geometry on this mesh
Every cell is a box, so all the general finite-volume machinery collapses to 1-D formulas per direction. For a face $f$ between an owner cell $P$ (lower index) and a neighbour cell $N$:

- **Area vector** $\mathbf S_f$ points from $P$ to $N$; e.g. an $x$-face has $\mathbf S_f = \Delta y\,\Delta z\,\mathbf e_x$. Volume $V = \Delta x\,\Delta y\,\Delta z$.
- **Linear interpolation weight** (owner side), from `surfaceInterpolation::makeWeights`:
  $$w_f = \frac{x_N - x_f}{x_N - x_P}, \qquad \phi_f = w_f\,\phi_P + (1-w_f)\,\phi_N .$$
  $w_f = \tfrac12$ in $x$ and $z$; in $y$ it varies because of the grading. Across a periodic face, the distances wrap around the domain.
- **Delta coefficient** $\delta_f = 1/|x_N - x_P|$. At a wall face, $\delta_f = 1/(\text{distance from the cell centre to the wall}) = 2/\Delta y_P$.
- **Wall faces**: interpolation returns the boundary value itself (weight 1 on the boundary value).

The mesh points come from `blockMesh` (formula in `channel395/tools/make_grid.py`) and are **written in ASCII with 6 significant digits**; OpenFOAM computes with those rounded values (A13, to verify).

## 3. The building blocks
Sums run over the 6 faces of cell $P$; $\mathbf S_f$ is taken **outward from $P$** in these sums.

**Flux** (`fvc::flux`): $\;\phi_f = \mathbf S_f \cdot \mathbf U_f$ (interpolated $\mathbf U$). At walls $\phi_f = 0$.

**Gradient** (`fvc::grad`, Gauss linear; `gaussGrad.C`):
$$(\nabla \psi)_P = \frac{1}{V_P}\sum_f \mathbf S_f\,\psi_f .$$
For a vector, OpenFOAM's convention is $(\nabla\mathbf U)_{ij} = \partial_i U_j$ (row = derivative direction).
The gradient field also gets **wall-face values** (`gaussGrad::correctBoundaryConditions`): start from the adjacent cell's gradient, then replace its wall-normal part by the one-sided derivative
$$(\nabla\mathbf U)_b = (\nabla\mathbf U)_P + \mathbf n\big(\partial_n \mathbf U - \mathbf n\cdot(\nabla\mathbf U)_P\big), \qquad \partial_n\mathbf U = (\mathbf U_b - \mathbf U_P)\,\delta_b .$$
These wall values matter in one place: the explicit stress term below.

**Divergence of a face flux** (`fvc::div(phi)`): $\;\frac{1}{V_P}\sum_f \phi_f$.

**Convection matrix** (`fvm::div(phi,U)`, Gauss linear; `gaussConvectionScheme.C`). Row $P$ gets, for each face, $\phi_f\big(w_f \mathbf U_P + (1-w_f)\mathbf U_N\big)$ with $\phi_f$ outward from $P$. So the diagonal includes $\sum_f w_f\phi_f$, and it keeps the $\sum_f \phi_f$ part (not exactly zero, since the flux is only divergence-free to solver tolerance).

**Laplacian matrix** (`fvm::laplacian(Γ, ψ)`): row $P$ gets $\sum_f \Gamma_f |\mathbf S_f|\,\delta_f\,(\psi_N - \psi_P)$, with $\Gamma_f$ linearly interpolated (at a wall: the wall value of $\Gamma$, and $\psi_N$ is the wall value).

**Matrix form.** Each equation is stored as $a_P\psi_P + \sum_{nb} a_{nb}\psi_{nb} = b_P$ (7-point stencil). OpenFOAM's two derived quantities (`fvMatrix::A`, `fvMatrix::H`):
$$A_P = \frac{a_P}{V_P}, \qquad \mathbf H_P = \frac{b_P - \sum_{nb} a_{nb}\,\mathbf U_{nb}}{V_P}.$$
(OpenFOAM also adds a correction to $H$ when the boundary coefficients differ between components; here they are identical for $U_x, U_y, U_z$, so it vanishes.) $H$ uses the **current** $\mathbf U$.

## 4. One time step
Index $n$ = old time level, $n{+}1$ = new. Before the loop: $\nu_t$ from WALE with the initial $\mathbf U$ (`turbulence->validate()`), and $\phi = \text{flux}(\mathbf U^0)$ (`createPhi.H`; no `phi` file is shipped). Pressure-gradient state of the forcing: $G_0 = 0$, $\delta G = 0$.

**Time coefficients** (`backwardDdtScheme.C`). On the **first step**, OpenFOAM's `backward` falls back to Euler ($\Delta t_0$ is set to a huge number when `timeIndex < 2`):
$$c = 1,\ c_{00} = 0 \quad(\text{step }1); \qquad c = \tfrac32,\ c_{00} = \tfrac12 \quad(\text{after}); \qquad c_0 = c + c_{00}.$$
The time derivative is $\big(c\,\psi^{n+1} - c_0\,\psi^{n} + c_{00}\,\psi^{n-1}\big)/\Delta t$.

**Step 1: assemble the momentum matrix** (`UEqn.H`):
$$\underbrace{\frac{c\,V}{\Delta t}}_{\text{diag}}\mathbf U^{n+1} + \text{conv}(\phi^n,\mathbf U^{n+1}) - \text{lap}(\nu_{\text{eff}},\mathbf U^{n+1}) = \frac{V}{\Delta t}\big(c_0\mathbf U^n - c_{00}\mathbf U^{n-1}\big) + V\,\nabla\!\cdot\!\big(\nu_{\text{eff}}\,\text{dev2}((\nabla\mathbf U^n)^T)\big) + V\,G\,\mathbf e_x$$
- $\nu_{\text{eff}} = \nu + \nu_t$ (cell values; wall values $\nu + \nu_{t,P}$).
- The explicit stress term (`linearViscousStress::divDevRhoReff`): $\text{dev2}(T) = T - \tfrac23\,\text{tr}(T)\,I$. The divergence of a tensor is $\frac1V\sum_f \mathbf S_f\cdot T_f$ (contract on the first index), with $T_f$ linearly interpolated from cell values, and at walls built from the wall-face gradient of §3. It uses $\mathbf U^n$ (the start-of-step field).
- $G = G_0 + \delta G$, the current pressure gradient of the forcing (`meanVelocityForce::addSup`).

**Step 2: forcing, constrain** (`meanVelocityForce::constrain`): store $r_A = 1/A_P$ from this matrix; then $G_0 \leftarrow G_0 + \delta G$, $\delta G \leftarrow 0$.

**Step 3: momentum predictor**: solve the matrix with the extra source $-V(\nabla p^n)_P$, each component separately. Then **forcing correct** (below).

**Forcing, correct** (`meanVelocityForce::correct`), used after the predictor and after each pressure correction:
$$\langle r_A\rangle = \frac{\sum r_A V}{\sum V}, \quad \langle U_x\rangle = \frac{\sum U_x V}{\sum V}, \quad \delta G = \frac{U_{\text{bar}} - \langle U_x\rangle}{\langle r_A\rangle}, \quad U_x \leftarrow U_x + r_A\,\delta G .$$
Two global sums per call (MPI reductions).

**Step 4: PISO correction, done twice** (`pEqn.H`):
1. $r_{AU} = 1/A_P$, $\;\mathbf{HbyA} = r_{AU}\,\mathbf H$ (wall value: $\mathbf U_b = 0$, `constrainHbyA`).
2. Predicted flux with the `ddtCorr` term (`backwardDdtScheme::fvcDdtPhiCorr`, `ddtScheme::fvcDdtPhiCoeff`):
   $$\phi^{*}_f = \mathbf S_f\cdot\mathbf{HbyA}_f + (r_{AU})_f\, k_f\,\frac{1}{\Delta t}\Big[\big(c_0\phi^n_f - c_{00}\phi^{n-1}_f\big) - \mathbf S_f\cdot\big(c_0\mathbf U^n - c_{00}\mathbf U^{n-1}\big)_f\Big],$$
   $$k_f = 1 - \min\!\Big(\frac{|\phi^n_f - \mathbf S_f\cdot\mathbf U^n_f|}{|\phi^n_f| + 10^{-15}},\ 1\Big), \qquad k_f = 0 \text{ at walls}.$$
   ($k_f$ is the v1712-and-earlier "standard" coefficient, the default.) This is OpenFOAM's form of **Rhie–Chow** coupling: it keeps the face flux tied to its own history, which stops checkerboard pressure on a collocated grid.
3. Pressure equation: $\sum_f (r_{AU})_f|\mathbf S_f|\delta_f\,(p_N - p_P) = \sum_f \phi^*_f$, walls contribute nothing (zero gradient). The **reference cell**: its diagonal coefficient is doubled (`fvMatrix::setReference`, value 0). 1st correction: `p` settings; 2nd: `pFinal`.
4. Flux: $\phi_f = \phi^*_f - (r_{AU})_f|\mathbf S_f|\delta_f\,(p_N - p_P)$ (`pEqn.flux()`). Divergence-free to solver tolerance.
5. Velocity: $\mathbf U = \mathbf{HbyA} - r_{AU}\,(\nabla p)_P$; then **forcing correct**.

The 2nd correction recomputes $\mathbf H$ with the corrected $\mathbf U$ (same matrix coefficients).

**Step 5: turbulence** (`WALE.C`), after PISO: with $g = \nabla\mathbf U$ (cell values, Gauss linear),
$$S_d = \text{dev}\big(\text{symm}(g\,g)\big), \quad k = \Big(\frac{C_w^2\,\Delta}{C_k}\Big)^2 \frac{(S_d\!:\!S_d)^3}{\Big((S\!:\!S)^{5/2} + (S_d\!:\!S_d)^{5/4}\Big)^2 + 10^{-15}}, \quad \nu_t = C_k\,\Delta\,\sqrt{k},$$
with $S = \text{symm}(g)$, $\Delta = V^{1/3}$, $\text{dev}(T) = T - \tfrac13\text{tr}(T) I$. (Using $\partial_i U_j$ or its transpose gives the same $S_d$.)

**Step 6: diagnostics and output** (printed every step by pimpleFoam; we print the same, to compare logs line by line): Courant number $\tfrac12\Delta t\max_P \frac{\sum_f|\phi_f|}{V_P}$ and its mean; continuity errors from $\nabla\cdot\phi$; the forcing's "uncorrected Ubar" and pressure gradient; linear-solver residuals and iteration counts.

## 5. Linear-solver stopping rule
OpenFOAM normalises residuals (`lduMatrix::solver::normFactor`):
$$\text{res} = \frac{\sum|b - A\psi|}{\sum\big(|A\psi - A\bar\psi| + |b - A\bar\psi|\big) + 10^{-20}}, \qquad \bar\psi = \text{average of }\psi .$$
A solve stops when res $<$ tolerance, or res $<$ relTol × initial res. The new solver uses the **same** normalisation and stopping rule, so "tolerance $10^{-6}$" means the same thing in both codes.

## 6. Global reductions per time step (what limits scaling)
Each of these is an `MPI_Allreduce` across all ranks:
- forcing: 2 sums × 3 calls;
- every linear solve: 2 for the norm factor, then at least 1 per iteration (CG: 2–3; GAMG adds a coarsest-level solve);
- diagnostics: Courant number (max and sums), continuity errors.

Counting these in both codes is the first scaling measurement (`bench/mpicount`).

### 6.1 What a tuned OpenFOAM could change at scale (v2606 source, read 2026-12-13; the tutorial uses none of it)
This matters for a fair baseline at $10^4$–$10^6$ ranks (ADR-0004 rule 2). The projected strong-scaling margin at $p \ge 10^5$
depends on OpenFOAM's latency term, which is 44–84 % of its projected step there (`item2-tunedOF-projection-desk`).
- **Solvers in `src/OpenFOAM/matrices/lduMatrix/solvers/`:**
  - `FPCG` combines PCG's global reductions (fewer Allreduce per iteration).
  - `PPCG` / `PPCR` are pipelined CG and CR (Ghysels and Vanroose; implementation after Eller and Gropp). Each hides one non-blocking
    reduction (`UPstream::Request`) behind the iteration's local work. At strong scale the local work per rank is small, so they hide at
    most that much. Cools et al. (arXiv:1905.06850, `claimed`) report the gain in exactly that regime, with some loss of attainable accuracy.
- **GAMG** (`GAMGAgglomeration.C`, `GAMGSolver.C`):
  - `nCellsInCoarsestLevel` defaults to 10 per processor. Without processor agglomeration the coarsest level therefore grows with $p$
    (about $10p$ cells). It is solved iteratively (`directSolveCoarsest` defaults to false), with reductions over all ranks.
  - `processorAgglomerator` (default: none) can be `masterCoarsest`, `procFaces`, `eager` or `manual`. It gathers coarse levels onto
    fewer ranks.
  - The v2212 release notes (openfoam.com/node/484, a vendor test, `claimed`) say several masters beat a single master at 1728
    processors, and the coarsest level's growth limits it at higher counts.
- **Consequence for our model (A-055).** `bench/model/geometry.py` charges OpenFOAM `k0` collectives per step: the count measured at
  np 4, held fixed in $p$.
  - Measured so far: 386 / 405 / 413 Allreduce per step at stock / x4 / x16, np 4 only (`o004-mpi-profile`). The dependence on $p$ is
    not measured.
  - If the stock GAMG coarsest-level iterations grow with $p$, a fixed `k0` is generous to OpenFOAM at scale. A tuned-at-scale
    configuration (masterCoarsest, or PPCG/FPCG on the coarsest level) could pull it back.
  - Cheap discriminating measurement (counts only, not timings, so oversubscription is fine): pimpleFoam x16 for a few steps under
    `--mpicount` at np 1, 2, 4, 8, 16, 32, 64 on one lab machine, stock GAMG and `processorAgglomerator masterCoarsest`. That gives
    `k0(p)` for both, to bracket v11.

## 7. Allowed differences (A12)
- **Linear solver internals**: OpenFOAM uses GAMG for $p$; the new solver starts with preconditioned CG. Same stopping rule, so fields agree to solver tolerance. For the step-by-step comparison both codes run with tight tolerances.
- **Order of summation** differs, so results differ in the last bits. Turbulence amplifies such differences, so after many steps compare **statistics** (mean velocity, Reynolds stresses), not snapshots.

## 8. Validation targets
1. **New solver vs pimpleFoam**, same mesh, same initial field (make sure it *is* the same: see the renumbering pitfall in §1): fields after each of the first ~50 steps agree to solver tolerance (both run with tight tolerances), and the logs (Courant number, forcing pressure gradient, residuals) agree line by line.
2. **Mean velocity profile vs DNS** (the prof's check, 2026-12-11): average over time and over $x$, $z$, and both halves of the channel, then plot
   $$u^+ = \frac{\langle U\rangle}{u_\tau}, \qquad y^+ = \frac{y\,u_\tau}{\nu}, \qquad u_\tau = \sqrt{\bar G\,\delta}\quad(\bar G = \text{mean driving force per unit mass}),$$
   with $y^+$ on a log axis, against the DNS of **Moser, Kim & Mansour (1999), $Re_\tau = 395$**, from UT Austin's turbulence database (`chan395.means`, `chan395.reystress`). Expected shape: $u^+ = y^+$ for $y^+ \lesssim 5$, and $u^+ \approx \tfrac{1}{\kappa}\ln y^+ + B$ ($\kappa \approx 0.41$, $B \approx 5.2$) in the log region. $u_\tau$ is force-based for both codes (`docs/validation-protocol.md` §3; for pimpleFoam the `meanVelocityForce` gradient, which equals the viscous wall-gradient value to $10^{-4}$, O-007). This 60k-cell LES is coarse, so **pimpleFoam itself will not match the DNS exactly**. The bar is ADR-0003/ADR-0007: both codes are compared with the DNS ($U^+$ and the stresses), and ours must be at least as close as pimpleFoam's.


## 9. Measured communication per time step (60k cells, 4 ranks, rank 0; previous attempt, M5)
Difference of a 120-step and a 60-step run, divided by 60, so start-up cancels:
| MPI call | per step | kB sent per step |
|---|---|---|
| Isend / Irecv / Test | 1857.3 each | 5166.3 (Isend) |
| Waitall | 619.1 | |
| **Allreduce** | **394.5** | 3.7 |

GAMG pressure iterations per step: about 6 (60k cells) and 10 (0.93M cells), flat in rank count. Compare our solver: 3 reductions per step.

**Re-measured with `bench/mpicount` (O-004, run record `o004-mpi-profile`, 2026-12-11).** Setup: 4 P-core ranks, stock numerics,
$\Delta t$ 0.2, the replicated sizes started from the tiled stock field (`run_baseline.sh SIZE=`). Start-up is cancelled by a long
minus a short run. Per step and rank:

| size | cells | Allreduce | Isend | p2p kB sent | MPI share of the step | latency exposure (20 µs injected) |
|---|---|---|---|---|---|---|
| stock | 60k | 386 | 1822 | 4604 | 9 % | 1.01 |
| x4 | 240k | 405 | 2112 | 11506 | 4 % | — |
| x16 | 960k | 413 | 2379 | 31728 | 3 % | 0.94 |

- This reproduces the M5 numbers above at the stock size.
- The collective count grows slowly with size, plausibly from more linear-solver iterations, but this is not attributed per call site.
- Exposure ≈ 1 means pimpleFoam overlaps none of the injected latency.
- Our solver in the same runs: 4 Allreduce (3 flow-rate corrections + 1 CFL check), 12 all-to-alls and 50 halo messages per step;
  exposure 1.04 at the stock size.
Card: [global-reductions-per-step](../techniques/global-reductions-per-step.md).

## 10. Where to read the source (token budget: read functions, not files)

Paths are relative to `$WM_PROJECT_DIR` and follow the **ESI layout**. Foundation paths differ in places; use `find $WM_PROJECT_DIR/src -name '<file>'` if one is missing. Read **only what is listed**: the tree is huge, and opening it blindly wastes time and tokens.

## Stage 1: the solver loop (1–2 h)
1. `applications/solvers/incompressible/pimpleFoam/pimpleFoam.C`: the time loop. Foundation 11+: `applications/modules/incompressibleFluid/`.
2. `.../pimpleFoam/UEqn.H`: momentum assembly; `fvOptions(U)` is where `meanVelocityForce` enters.
3. `.../pimpleFoam/pEqn.H`: the pressure equation and flux correction (compare with [[01-channelfoam-overview]] step 3).
4. `src/fvOptions/sources/derived/meanVelocityForce/` (ESI) or `src/fvConstraints/meanVelocityForce/` (Foundation): the bulk-velocity forcing and its global volume averages.

*Look for:* every `gSum`, `gMax`, `gAverage`, `reduce(`. Each is a global reduction. Note them in [[journal]].

## Stage 2: the matrix and the solvers (half a day)
5. `src/OpenFOAM/matrices/lduMatrix/lduAddressing/`: the face-based addressing (`lowerAddr`, `upperAddr`).
6. `src/OpenFOAM/matrices/lduMatrix/lduMatrix/lduMatrixATmul.C`: **the SpMV (`Amul`)**, the kernel analysed in [[03-roofline]]. See how the interface (halo) update brackets it: `initMatrixInterfaces` and `updateMatrixInterfaces`.
7. `src/OpenFOAM/matrices/lduMatrix/solvers/PCG/PCG.C`: count the `gSumProd` / `gSumMag` calls per iteration. Those are the reductions.
8. `src/OpenFOAM/matrices/lduMatrix/preconditioners/DICPreconditioner/`: purely local, which is why iterations rise with ranks.
9. `src/OpenFOAM/matrices/lduMatrix/solvers/GAMG/`: agglomeration and the coarsest-level solve (another global coupling).

## Stage 3: the halo machinery (half a day)
10. `src/OpenFOAM/matrices/lduMatrix/lduAddressing/lduInterface/processorLduInterface*`: how coefficients cross processor boundaries.
11. `src/finiteVolume/fields/fvPatchFields/constraint/processor/processorFvPatchField.C`: halo update for fields (`initEvaluate` / `evaluate`).
12. `src/Pstream/mpi/` (`UPstream*.C`, `allReduce*`): where OpenFOAM's `reduce` turns into `MPI_Allreduce` and point-to-point calls. This is what `mpicount` intercepts.

## Stage 4: field algebra cost (optional)
13. `src/OpenFOAM/fields/Fields/Field/FieldFunctions*`, `tmp/`: why `a*b + c` allocates and streams temporaries.
