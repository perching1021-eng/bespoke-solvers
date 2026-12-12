# channel395 solver v0: design (salvaged)

**Provenance:** written 2026-12-11 in the previous attempt (`git show c0d11ea:archive/sproj-2026-12/notes/08-channel395-solver-design.md`) as the contract for the code now in
`solvers/channel395/`. Aniruddh chose the *channel-optimised method* there, rather than copying pimpleFoam. Choices made within it are
listed as assumption A17 in `git show c0d11ea:archive/sproj-2026-12/00-assumptions-and-open-questions.md`. In this repo it is the **implemented
candidate** for ADR-0006. The agents accept or replace it in T-011.

Case (same as `cases/channel395/README.md`): domain $4 \times 2 \times 2$, periodic in $x$ and $z$, walls at $y = 0, 2$;
$40 \times 50 \times 30$ cells graded in $y$; $\nu = 2\times10^{-5}$; $U_{\text{bar}} = 0.1335$; WALE LES; $\Delta t = 0.3$ (the tutorial uses 0.2; §4).

## 1. Equations
Filtered incompressible Navier–Stokes with an eddy viscosity $\nu_{\text{eff}} = \nu + \nu_t$:
$$\frac{\partial u_i}{\partial t} + \frac{\partial (u_i u_j)}{\partial x_j} = -\frac{\partial p}{\partial x_i} + \frac{\partial}{\partial x_j}\Big[\nu_{\text{eff}}\Big(\frac{\partial u_i}{\partial x_j} + \frac{\partial u_j}{\partial x_i}\Big)\Big] + f\,\delta_{i1}, \qquad \frac{\partial u_j}{\partial x_j} = 0 .$$
$f(t)$ is whatever uniform force keeps the bulk velocity at $U_{\text{bar}}$ (constant flow rate, like OpenFOAM's `meanVelocityForce`).

## 2. Grid and staggering (why: no checkerboard pressure, no Rhie–Chow fix needed)
- $p$ and $\nu_t$ live at **cell centres** $(x_i, y_j, z_k)$.
- $u$ lives on **$x$-faces**: `u(i,j,k)` is at the low-$x$ face of cell $(i,j,k)$, i.e. at $x$-node $i$. Likewise `v(i,j,k)` at the low-$y$ face (node $y_j$), `w(i,j,k)` at the low-$z$ face. So every array has the same shape as the cell arrays (M1's `Field`).
- Notation in $y$: cell height $\Delta y_j = y^n_{j+1} - y^n_j$; centre-to-centre distance at face $j$: $h_j = y_j - y_{j-1}$. $x$ and $z$ are uniform: $\Delta x$, $\Delta z$.
- **Walls:** $v = 0$ on the wall faces ($j = 0$ and $j = N_y$). For $u$ and $w$, the ghost cell beyond the wall is the mirror image, $u_{-1} = -u_0$, with $h_0 = \Delta y_0$ (the distance from $u_0$ to its mirror), which puts $u = 0$ on the wall to second order. The top wall is handled the same way.

## 3. Discrete operators (second order, central)
**Divergence** at a cell centre:
$$(Du)_{ijk} = \frac{u_{i+1} - u_i}{\Delta x} + \frac{v_{j+1} - v_j}{\Delta y_j} + \frac{w_{k+1} - w_k}{\Delta z}.$$
**Gradient** of $p$ at the faces: $\;(G_x p)_i = \frac{p_i - p_{i-1}}{\Delta x},\; (G_y p)_j = \frac{p_j - p_{j-1}}{h_j},\; (G_z p)_k = \frac{p_k - p_{k-1}}{\Delta z}$; zero on wall faces.
**Pressure Laplacian** $L = DG$ (exactly the operator that makes the projection exact):
$$(Lp)_{ijk} = \frac{p_{i+1} - 2p_i + p_{i-1}}{\Delta x^2} + \frac{1}{\Delta y_j}\Big[\frac{p_{j+1} - p_j}{h_{j+1}} - \frac{p_j - p_{j-1}}{h_j}\Big] + \frac{p_{k+1} - 2p_k + p_{k-1}}{\Delta z^2},$$
where a wall-face term $\frac{p_j - p_{j-1}}{h_j}$ is **zero** (no flow through the wall).
**Convection**, divergence form, for $u$ at face $i$ (control volume between centres $i-1$ and $i$):
$$C_u = \frac{\bar u_i^2 - \bar u_{i-1}^2}{\Delta x} + \frac{(\tilde v\,\hat u)_{j+1} - (\tilde v\,\hat u)_j}{\Delta y_j} + \frac{(\tilde w\,\check u)_{k+1} - (\tilde w\,\check u)_k}{\Delta z},$$
with $\bar u_i = \frac12(u_i + u_{i+1})$ (centre value), $\tilde v$ = $v$ averaged in $x$ to the $u$ column, $\hat u = \frac12(u_j + u_{j+1})$ = $u$ averaged in $y$ to the face, and the same pattern in $z$. At walls the flux is zero because $v = 0$. $v$ and $w$ follow the same pattern.

**Interpolation rule (symmetry-preserving, Verstappen & Veldman 2003; corrected in A-001).** The *convected* velocity at a control-volume face is the plain average of its two neighbours, never the distance-weighted interpolation, even on the graded $y$ axis. The *convecting* velocity through an $x$- or $z$-face of the $v$ control volume (height $h_j$, between centres $j-1$ and $j$) is the flux average of the two cells it overlaps, $\tilde u = (\Delta y_{j-1} u_{j-1} + \Delta y_j u_j)/(2h_j)$, so that discrete continuity holds on that volume. Together these make the convection operator skew-symmetric, so it conserves kinetic energy exactly on any $y$ grading. The salvaged v0 used distance weights for both. That conserved energy only on uniform grids: at the case grading (10.7) the inviscid energy error was $+1.9\%$ and did not shrink with $\Delta t$ (`tests/run_tests.sh`, `m3-inv-g`).
**Viscous stress**, for $u$: $\frac{\tau_{xx,i} - \tau_{xx,i-1}}{\Delta x} + \frac{\tau_{xy,j+1} - \tau_{xy,j}}{\Delta y_j} + \frac{\tau_{xz,k+1} - \tau_{xz,k}}{\Delta z}$, where
$$\tau_{xx} = 2\nu_{\text{eff}}\frac{u_{i+1} - u_i}{\Delta x}\ \text{(cell centre)}, \qquad \tau_{xy} = \nu_{\text{eff}}\Big(\frac{u_j - u_{j-1}}{h_j} + \frac{v_i - v_{i-1}}{\Delta x}\Big)\ \text{(cell edge)},$$
and $\nu_{\text{eff}}$ at an edge is the average of the 4 surrounding centres (linear weights in $y$). The second (transpose) term is kept because $\nu_t$ varies in space.

## 4. Time stepping: RK3 + projection
Low-storage 3-stage Runge–Kutta (Spalart, Moser & Rogers 1991, the scheme of the MKM DNS), fully explicit:
$$\gamma = \big(\tfrac{8}{15}, \tfrac{5}{12}, \tfrac34\big), \quad \zeta = \big(0, -\tfrac{17}{60}, -\tfrac{5}{12}\big), \quad \alpha_k = \gamma_k + \zeta_k = \big(\tfrac{8}{15}, \tfrac{2}{15}, \tfrac13\big).$$
Substep $k = 1, 2, 3$, with $R = -C(u) + V(u)$ (convection and viscous terms):
1. $R^k = R(u^{k-1})$
2. $u^* = u^{k-1} + \Delta t\,(\gamma_k R^k + \zeta_k R^{k-1}) - \alpha_k \Delta t\, G p^{k-1}$
3. solve $L\phi = \dfrac{D u^*}{\alpha_k \Delta t}$ (§5)
4. $u^k = u^* - \alpha_k \Delta t\, G\phi$, $\;p^k = p^{k-1} + \phi$. Now $Du^k = 0$ to round-off.
5. **flow rate:** $u^k \leftarrow u^k + (U_{\text{bar}} - \langle u^k\rangle)$, where $\langle\cdot\rangle$ is the volume average. A uniform shift keeps $Du = 0$. The shift divided by $\alpha_k\Delta t$ is the forcing $f$ (logged).

**Stability and time step:** convective CFL $\Delta t \max \sum_i |u_i|/\Delta x_i \lesssim \sqrt3$, and explicit diffusion (limit $\Delta t \approx 2$ on this mesh). Measured CFL at $\Delta t = 0.2$ (the OpenFOAM tutorial's step): 0.55–0.75 with WALE. **The standard step is $\Delta t = 0.3$ on the stock $40\times50\times30$ mesh** (max CFL ≈ 1.2): A-006 found the same statistics as at 0.2 within the half-window spread, while 0.4 (max CFL 1.65) lowers $\mathrm{Re}_\tau$ by ~1 % (run records `a006-dt0-3`, `-4`, `-5`; card `kb/techniques/cfl-limited-time-step.md`). A fixed step does not transfer in general: on $80\times50\times60$, $\Delta t = 0.3$ (max CFL 2.1) is outside $2\sigma$ of $\Delta t = 0.17$ (`a008-x2z2-dt03` vs `-dt017`). On $40\times50\times60$ it happens to stay within $2\sigma$ of $\Delta t = 0.15$ (`t017-z2-dt015`). **CFL-adaptive $\Delta t$ (A-007):** `time.cfl` = $C$ sets $\Delta t = C/\max\sum_i|u_i|/\Delta x_i$ every step; $C = 1.0$ reproduces the $\Delta t = 0.3$ statistics on the stock mesh at the same mean step (`a007-cfl1-0`), $C = 1.2$ does not (`a007-cfl1-2`). Statistics are weighted by time, and `restart.txt` stores $\Delta t$. Scorecard and hold-out runs use $C = 1.0$. Refined meshes may need implicit wall-normal diffusion later (§9).

## 5. Pressure solver: FFT in $x$ and $z$, tridiagonal in $y$ (direct, no iterations)
$x$ and $z$ are periodic and uniform, so the discrete Fourier modes are exact eigenvectors of the $x$ and $z$ parts of $L$. With a real-to-real (half-complex) FFT of length $N$, entry $m$ has the eigenvalue
$$\lambda(m) = -\frac{4}{\Delta^2}\sin^2\!\Big(\frac{\pi m}{N}\Big), \qquad m = 0, \dots, N-1$$
(the same formula for the cosine and sine parts, since $\sin^2(\pi(N-m)/N) = \sin^2(\pi m/N)$). For each pair $(m_x, m_z)$ what remains is a **tridiagonal system in $y$**:
$$a_j\hat\phi_{j-1} + \big(b_j + \lambda_x + \lambda_z\big)\hat\phi_j + c_j\hat\phi_{j+1} = \hat r_j, \qquad a_j = \frac{1}{\Delta y_j h_j},\ c_j = \frac{1}{\Delta y_j h_{j+1}},\ b_j = -(a_j + c_j),$$
with $a_0 = 0$ and $c_{N_y-1} = 0$ (walls). Solved by the Thomas algorithm. The mode $(0,0)$ is singular (pressure is defined up to a constant): its last pivot is zero, so set $\hat\phi_{N_y-1} = 0$ there; the right-hand side is compatible, so all other equations still hold. Inverse FFTs, then divide by $N_x N_z$.

## 6. Parallel layout and communication
- **Main layout: $x$-pencils.** The rank grid is $1 \times p_y \times p_z$: each rank holds full $x$ lines (so the $x$-FFT is local) and a block of $y$ and $z$. Halo exchanges in $y$ and $z$ only; the $x$ ghosts wrap around inside the rank.
- **Transposes** for the pressure solve (`MPI_Alltoallv` within sub-communicators):
  - $X \to Z$ within the $p_z$ ranks that share a $y$ block: $z$ becomes whole, $x$ is split $p_z$ ways;
  - $Z \to Y$ within the $p_y$ ranks that share an $x$ block: $y$ becomes whole, $z$ is split $p_y$ ways.
  Forward: FFT$_x$ → $X\!\to\!Z$ → FFT$_z$ → $Z\!\to\!Y$ → tridiagonal solves → back the same way. **4 all-to-alls per pressure solve, and no global reduction inside it.**
- **Per time step** (3 substeps): 12 all-to-alls; about 6 halo exchanges per substep; 1 global sum per substep (flow rate); 1 global max per step (CFL). Compare pimpleFoam: dozens to hundreds of global reductions per step (linear-solver iterations), [what pimpleFoam computes](../../kb/solvers/openfoam.md) §6.
- Maximum ranks for the 60k mesh: $p_y \le 30$ (the $z$ split in the $Y$ layout) and $p_z \le 30$; larger runs use larger meshes (weak scaling).

## 7. LES model: WALE on the staggered grid
$\nu_t$ at cell centres from the velocity gradient $g_{ij} = \partial u_j/\partial x_i$ at the centre: diagonal terms from the two faces of the cell (e.g. $(u_{i+1}-u_i)/\Delta x$); off-diagonal terms from face-interpolated values, Gauss style (as OpenFOAM's input to WALE). Then the WALE formula of [what pimpleFoam computes](../../kb/solvers/openfoam.md) §4 step 5, with $\Delta = V^{1/3}$, $C_k = 0.094$, $C_w = 0.325$. **$\nu_t = 0$ on the walls** (WALE gives $\nu_t \propto y^3$ there; OpenFOAM uses zero gradient instead, a small difference). Computed once per time step, at the start.

## 8. Validation and performance plan
- **Pressure solver:** apply $L$ to a random field, solve, recover it to round-off, on many rank layouts.
- **Operators and time stepping:** $Du = 0$ to round-off after each projection; a 2D Taylor–Green vortex in $x$–$z$ decays at the analytic rate with second-order convergence; laminar channel flow relaxes to the parabolic profile with the right wall shear.
- **Turbulent channel (the real check):** start from OpenFOAM's developed field (interpolated) or a perturbed profile; run past the transient; average over time, $x$, $z$ and both halves; compute $u_\tau$ from the wall shear; plot $u^+(y^+)$ and the Reynolds stresses against the **MKM DNS** and against **pimpleFoam** on the same mesh. Acceptance (A16): at least as close to the DNS as pimpleFoam.
- **Performance:** time per step and per cell; **strong scaling** (fixed mesh, more ranks) and **weak scaling** (fixed cells per rank, larger mesh) against pimpleFoam; communication counters from `core::stats`.

## 9. Known trade-offs (decide later by measurement)
- At very large core counts the **all-to-all transposes** dominate, especially in weak scaling (each rank talks to $p_y$ or $p_z$ others). Alternatives: overlapping communication with the FFTs, or a geometric multigrid pressure solver (neighbour-only communication, but iterative).
- Explicit diffusion may limit $\Delta t$ on refined meshes (the first wall cell shrinks): then treat wall-normal diffusion implicitly (tridiagonal in $y$).
- **Reduced precision** (Aniruddh's idea, 2026-12-11, after M5; FP32, changed from FP16 the same day): store and compute in FP32 instead of FP64. FP32 has about 7 significant digits and range up to $\sim 10^{38}$, so scaling is rarely needed; the accuracy risks are the pressure solve (rounding error grows with the conditioning of $L$, $\sim 10^4$ here, so the divergence after projection would be $\sim 10^{-4}$–$10^{-6}$ relative instead of $10^{-14}$) and long sums (bulk velocity, statistics). Fixes: mixed-precision iterative refinement (FP32 FFT solve, FP64 residual, correction; one or two rounds), and FP64 or compensated accumulation for sums. Expected gain: half the bytes per field and twice the SIMD width (AVX2: 8 floats vs 4 doubles), so up to ~2× for this memory-bound code (`docs/performance-methodology.md` §4).
