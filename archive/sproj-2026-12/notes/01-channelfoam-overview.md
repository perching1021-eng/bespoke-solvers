---
tags: [openfoam, cfd, notes]
aliases: [channelFoam, PISO loop]
---
# 01 · channelFoam: what it is and what it computes

**What it is.** The original channelFoam was OpenFOAM's incompressible LES solver for flow in a channel. Mainline OpenFOAM retired it; the same job is now done by **pimpleFoam + the `meanVelocityForce` fvOption** (ESI), or by `foamRun -solver incompressibleFluid` (Foundation 11+). foam-extend still ships channelFoam. Canonical case: the `channel395` tutorial, $Re_\tau=395$, a box periodic in $x$ (streamwise) and $z$ (spanwise) with walls at $y=0,2$.

## Equations
Filtered incompressible Navier–Stokes, with $p$ the kinematic pressure:
$$\nabla\cdot\bar{\mathbf u}=0,\qquad \partial_t\bar{\mathbf u}+\nabla\cdot(\bar{\mathbf u}\bar{\mathbf u})=-\nabla\bar p+\nabla\cdot\big[\nu_{\mathrm{eff}}(\nabla\bar{\mathbf u}+\nabla\bar{\mathbf u}^T)\big]+\Pi\,\hat{\mathbf e}_x,\qquad \nu_{\mathrm{eff}}=\nu+\nu_{\mathrm{sgs}}$$
Periodic boundaries cannot carry a mean pressure drop, so the driving gradient $\Pi$ is a uniform body force, retuned every step to hold the bulk velocity at $U_b$.

## One time step
1. **Subgrid model:** update $\nu_{\mathrm{sgs}}$, e.g. Smagorinsky $(C_s\Delta)^2|\bar S|$.
2. **Momentum:** assemble the sparse matrix and split it into diagonal $A$ (`UEqn.A()`) and $H(\mathbf u)$ (`UEqn.H()`, neighbour terms plus sources):
$$A\mathbf u=H(\mathbf u)-\nabla p\;\Rightarrow\;\mathbf u=A^{-1}H-A^{-1}\nabla p.$$
3. **PISO correctors** (`nCorr`, usually 2). Impose $\nabla\cdot\mathbf u=0$ on the expression above:
$$\nabla\cdot(A^{-1}\nabla p)=\nabla\cdot\phi^\dagger,\qquad \phi^\dagger_f=(A^{-1}H)_f\cdot\mathbf S_f.$$
Then correct the fluxes $\phi$ and set $\mathbf u\leftarrow A^{-1}H-A^{-1}\nabla p$. **The pressure equation is just continuity imposed on the discrete momentum equation.**
4. **Mean-flow forcing:**
$$U_b^*=\frac{\sum_i(\hat{\mathbf e}\cdot\mathbf u_i)V_i}{\sum_iV_i},\quad \delta\Pi=\frac{U_b-U_b^*}{\langle A^{-1}\rangle_V},\quad \mathbf u\mathrel{+}=A^{-1}\delta\Pi\,\hat{\mathbf e}.$$
The volume averages are global sums, so each costs one `MPI_Allreduce`.

## Where the time goes
- The **pressure Poisson equation** is elliptic: every cell couples to every other, so it needs many solver iterations, each with global reductions. It usually dominates.
- With LES time steps, warm starts can make it cheap, and then **assembly** dominates instead.
- **Measure, don't assume.** On ESI builds, the `profiling` switch that [[bench/README|setup_case.sh]] adds gives a per-section breakdown.

Related: [[02-parallel-openfoam]], [[03-roofline]], [[reading-guide/openfoam-source-map|source map]].
