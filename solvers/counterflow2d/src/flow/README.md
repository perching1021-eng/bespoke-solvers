# Module: flow

**Owner of last major change:** aniruddh · **Task(s):** O-026, O-027 · **ADR:** 0011

## Purpose
One time step of the low-Mach flame: chemistry, scalars, momentum and pressure. Works for any mechanism the chemistry kernel reads.

## Interface
```cpp
flow::Solver s(block, mechanism, inert, problem, numerics);
const flow::Report& r = s.step(t_stop);  // one step, landing on t_stop. Collective
s.q, s.rate, s.w, s.p, s.T, s.prop;      // state; owned cells are valid, halos may not be
```
`flow::Pressure` solves $\nabla\cdot(\rho^{-1}\nabla x) = f$ on its own and is tested on its own.

## Algorithm
Central second-order differences on a staggered grid. One step from $t^n$ to $t^{n+1}$, with $c$ the mean transport rate of the last step:
1. **Mass fluxes** at the half step, extrapolated in time. The density on a face is that of the mean specific volume, which makes the flux divergence consistent with $\nabla\cdot u$.
2. **Chemistry** per cell over $\Delta t$ at constant pressure: $\dot q = R(q) + c$ from $q^n$. Keep its mean chemical rate $\bar R$.
   With `keep_rate` $=k>0$, a cell reuses its last $\bar R$ until its state, or $c\,\Delta t$, has moved by more than $k$ chemistry tolerances since that integration.
   Limit: while a cell reuses its rate, a species that grows exponentially from below its tolerance grows only linearly. This gas starts at 2000 K and lights at once, so it does not show here.
   `keep_rate` is **not safe for a flame with a slow ignition delay**.
   With `balance`, ranks share the cells to integrate by the steps each took last time (`src/balance`).
3. **Scalars** by RKL2 [1]: $\dot q = T(q) + \bar R$ from $q^n$; then $c = (q^{n+1}-q^n)/\Delta t - \bar R$. In a settled flame, chemistry sees the transport it is in balance with, so
   the time step leaves no error there.
4. **Expansion rate** $S^{n+1}$ from the diffusion of the new state and the chemical rate extrapolated to $t^{n+1}$, plus the **mass feedback** $\theta\,D/(\rho\,\Delta t)$.
   $D$ is the mass per volume that the fluxes have brought into the cell so far and its density does not show. With the constraint alone $D$ grows without bound; with $\theta$ = `mass_feedback` = 0.1 it
   decays over about ten steps. $\theta = 0.5$ is unstable: on 200x80 the flame settles into a small cycle (on 100x40 it does not show). 0.35 and below are clean.
5. **Momentum** by RKL2 with the extrapolated pressure gradient, then the **pressure** correction so that $\nabla\cdot u^{n+1} = S^{n+1}$.

**Boundaries** are ghost cells. For scalars, a boundary value is the mean of cell and ghost, so the inner loop has no branches: each cell has four neighbour weights,
fixed over the stages of a step. Only gas that comes in through an outlet carries boundary values (293 K, N$_2$, total pressure $p_0$). The viscous normal stress at the outlets is that of `reactingFoam`.

**Pressure.** Conjugate gradients, preconditioned by the exact solve for constant density: cosine transform in $x$ (FFTW), tridiagonal in $y$, with four all-to-alls per iteration.

**Time step.** The smallest of: convective Courant number `courant`; 1.2 times the last step; `dt_max`; and a limit on how far $T$ may depart from a linear trend in one step (`change`, over
the starting temperature). The last one gives the abrupt start and ignition smaller steps without naming a time. Steps are never repeated.

[1] Meyer, Balsara and Aslam, J. Comput. Phys. 257 (2014).

## Performance notes
Not optimised yet. The all-to-alls of the pressure solve and the blocking halo exchange will limit strong scaling. The run's last lines give
the share of cells integrated, the steps per cell and the slowest rank's chemistry time against the mean.
With `keep_rate = 1`, 51 % of the cell steps are integrated in the one-reaction case and 40 % with GRI; all compared fields change by at most 5e-6 (record `o027-gri-100x40`).

## Tests
`tests/test_flow.cpp`, on 1 and 4 ranks: the pressure solve recovers a known solution at density ratio 7; four ranks agree with one through the start and ignition; halving the time step does not
move the settled flame; its heat release is right to 2 % on a 40x20 mesh; the mass error stays small.

## Open questions / TODO
- Mass is not conserved to round-off (the price of the divergence constraint). Measured: up to 0.4 % on 100x40 and 0.2 % on 200x80, at the start.
- GRI against a converged reference (O-022). Its own step and tolerance error on 100x40 is at most 4e-3 at 0.02 s and 1e-3 at 0.05 s in the gated fields except CO and OH (record `o027-gri-100x40`).
- **Outlets while gas comes in (first 8 ms).** On 400x160 a face that turns from outflow to inflow (293 K) can turn its neighbours, face by face, at any step size. `reactingFoam` does it on 800x320, so it belongs to
  the tutorial's outlet condition. The first 50 ms therefore depend on the mesh in both codes; from 0.1 s on they agree (O-022).
