# Module: flow

**Owner of last major change:** aniruddh · **Task(s):** O-026, O-027, O-033, O-036 · **ADR:** 0011

## Purpose
One time step of the low-Mach flame: chemistry, scalars, momentum and pressure. Works for any mechanism the chemistry kernel reads.

## Interface
```cpp
flow::Solver s(block, mechanism, inert, problem, numerics);
const flow::Report& r = s.step(t_stop);  // one step, landing on t_stop. Collective
s.q, s.rate, s.w, s.p, s.T, s.prop;      // state. To read: owned cells; to write: also the halos of q, w, p
```
`flow::Pressure` solves $\nabla\cdot(\rho^{-1}\nabla x) = f$ on its own and is tested on its own.

## Algorithm
Central second-order differences on a staggered grid. One step from $t^n$ to $t^{n+1}$, with $c$ the mean transport rate of the last step:
1. **Mass fluxes** at the half step, extrapolated in time. The density on a face is that of the mean specific volume, which makes the flux divergence consistent with $\nabla\cdot u$.
2. **Chemistry** per cell over $\Delta t$ at constant pressure: $\dot q = R(q) + c$ from $q^n$. Keep its mean chemical rate $\bar R$.
   With `keep_rate` $=k>0$, a cell reuses its last $\bar R$ until its state, or $c\,\Delta t$, has moved by more than $k$ chemistry tolerances since that integration.
   Limit: while a cell reuses its rate, a species that grows exponentially from below its tolerance grows only linearly. This gas starts at 2000 K and lights at once, so it does not show here.
   `keep_rate` is **not safe by itself for a flame with a slow ignition delay**, and less so the looser the absolute tolerance. Check it there: with the settings of `gri.ini` it delays the ignition of premixed
   CH$_4$ and air by at most 0.4 % at 1400, 1200 and 1100 K (record `a076-cold-cells`).
   With `keep_cold` $=m>1$, a cell colder than `cold` (800 K) may move $m$ times as far, $k\,m$ tolerances, before it is integrated again. The limit is chosen for methane,
   which does not light below 800 K. **Another fuel needs `tools/slow_ignition.py` again**, above all one with cool flames. So the rule is off by default and on in `config/gri.ini`. That script lights a mixing layer of cold methane and air
   at 1200 to 1400 K, which takes 4 to 30 ms: the time of ignition changes by less than 2e-4 (600 and 1000 K instead of 800 pass too). In the tutorial flame it cuts the whole run on 200x80 with 4 ranks by 14 % (record `speedups-timing`)
   and changes no gated quantity by more than 2.6e-4 (record `final-set-accuracy`).
   A rule on the rates (keep longer while the chemistry since the last integration made up less than 0.1 tolerance) looked just as good in the tutorial flame and **delayed this ignition by up to 1 %**: the
   tolerances are absolute, so radicals that grow from almost nothing count as quiet. A uniform gas cannot show it, because there only the chemistry moves a cell (record `a076-cold-cells`).
   Kept rates also make the result **sensitive to rounding**: when a cell is integrated again depends on a comparison, and a trace species may sit anywhere within its tolerance. Two builds, or two rank counts,
   agree to round-off early on, but by 0.5 s they differ by up to 3e-3 of the range in OH in single cells (rms 1.1e-4; $T$ 6e-5). The difference scales with the tolerance and stops there. Without kept rates it does not
   arise. A second condition (keep only while one step moves the cell by less than 0.1 tolerance) cured it on 100x40 but not on 200x80, for 1.5 times the work (same record).
   With `balance`, ranks share the cells to integrate by the steps each took last time (`src/balance`).
3. **Scalars** by RKL2 [1]: $\dot q = T(q) + \bar R$ from $q^n$; then $c = (q^{n+1}-q^n)/\Delta t - \bar R$. In a settled flame, chemistry sees the transport it is in balance with, so
   the time step leaves no error there.
   The stages work in **32 bits** and hold the change since the start of the step, $D_j = Y_j - q^n$. Transport is linear, $M(Y_j) = M(q^n) + L D_j$, so
   $D_1 = \tilde\mu_1\Delta t\,M(q^n)$ and $D_j = \mu D_{j-1} + \nu D_{j-2} + \Delta t\,(\tilde\mu L D_{j-1} + (\tilde\mu+\tilde\gamma) M(q^n))$. $M(q^n)$ and the sum $q^n + D$ are formed in 64 bits. Rounding is therefore
   relative to what one step changes, not to the scalar itself. Halos of the stages travel in 32 bits too. The mass each boundary lets in is still summed in 64 bits. It cuts the whole run on 200x80 with 4 ranks by 7 % (record
   `speedups-timing`) and moves the one-reaction flame by at most 1.8e-8 of the range on 100x40 and 200x80 (record `final-set-accuracy`).
4. **Expansion rate** $S^{n+1}$ from the diffusion of the new state and the chemical rate extrapolated to $t^{n+1}$, plus the **mass feedback** $D/(\rho\,\tau)$.
   $D$ is the mass per volume that the fluxes have brought into the cell so far and its density does not show. With the constraint alone $D$ builds up; with the feedback it decays over
   $\tau$ = `mass_time` = 1 ms, or over ten steps if that is longer. Two limits, both measured (record `o025-mass-feedback`): decay within two steps is unstable (on 200x80, not on 100x40),
   within three is not; and $\tau$ must not shrink with the step, or the solution stops converging in time.
5. **Momentum** by RKL2 with the extrapolated pressure gradient, then the **pressure** correction so that $\nabla\cdot u^{n+1} = S^{n+1}$.

**Boundaries** are ghost cells. For scalars, a boundary value is the mean of cell and ghost, so the inner loop has no branches: each cell has four neighbour weights,
fixed over the stages of a step. Only gas that comes in through an outlet carries boundary values (293 K, N$_2$, total pressure $p_0$). The viscous normal stress at the outlets is that of `reactingFoam`.

**Element totals.** With `elements = 1` the solver measures, every step, the mass of each element in the domain minus that at the start minus what crossed the boundaries
(`element_error`, over the mass of all gas). The boundary flux is accumulated through the same RKL2 stages as the scalars, so it is exactly what the scheme let in, and the errors of all elements add up to the
mass error to round-off. Chemistry conserves the elements by itself, since nothing is clipped; what the measurement shows is the mass error, split by element.

**Pressure.** Conjugate gradients, preconditioned by the exact solve for constant density: cosine transform in $x$ (FFTW), tridiagonal in $y$.
Data moves only inside a row or a column of the $p_x \times p_y$ blocks: block to $x$ lines (row), cosine transform, back to the block (row), now holding modes, block to $y$ lines (column), tridiagonal solves,
and the same way back. That is four all-to-alls among $p_x$ ranks and two among $p_y$ per iteration. The modes are independent of each other, so the result does not depend on who holds which.

**Time step.** The smallest of: convective Courant number `courant`; 1.2 times the last step; `dt_max`; and a limit on how far $T$ may depart from a linear trend in one step (`change`, over
the starting temperature). The last one gives the abrupt start and ignition smaller steps without naming a time. Steps are never repeated.
The first step is `first` = 1/8 of the largest stable step of explicit diffusion, so it falls with $\Delta x^2$ (9.3e-7 s on 200x80). It has no earlier velocities and misses some inflow; this mass error now falls with $\Delta x$.
With 1e-6 s on every mesh it grew. The flame still remembers its first step for a while: against `first` = 1/32, $T$ at 0.1 s differs by 2e-3 to 4e-3 of its range on 100x40 to 400x160 (record `a081-first-step`).

[1] Meyer, Balsara and Aslam, J. Comput. Phys. 257 (2014).

## Performance notes
**Scalars in cache.** On 200x80 the 53 species and their stages are far larger than a core's cache, so one stage after another is limited by memory. `advance_scalars` therefore takes a few scalars at a time
through all stages: as many as fit into `scalar_cache` kB, with 4 fields of 32 bits each. The results do not change with the number, bit for bit. The price is messages: each group exchanges its own halos in every stage. With few cells
per rank all scalars fit, and there is one exchange per stage as before. Measurements: record `o031-transport`.

**Messages of the pressure solve.** A rank sends $4(p_x-1) + 2(p_y-1)$ messages per iteration in the all-to-alls. Going from $x$ lines straight to $y$ lines, as before O-033, takes $2(p_x-1) + 2(p-1)$, and each rank then
talks to every other one. The price is bytes: up to $6N/p$ numbers per iteration instead of $4N/p$, for $N$ cells. With one row or one column of blocks, messages and bytes are the same as before.

**Process grid.** `px = py = 0` takes the grid with the shortest halos, which is not the one with the fewest messages here. On 200x80 with 64 ranks it is 16 x 4: $4 \cdot 15 + 2 \cdot 3 = 66$ messages per iteration. 8 x 8 needs
$4 \cdot 7 + 2 \cdot 7 = 42$, for halos of 25 + 10 cells instead of 12.5 + 20, 8 % longer. As $x$ costs twice as much as $y$, a grid with $p_x \le p_y$ is worth a try once messages dominate. `px` and `py` are run settings; the default is
unchanged, because only a timing on the target machine can decide.

**All-reduces of the pressure solve:** $2k + 1$ for $k$ iterations. The new residual norm comes from sums that are reduced anyway, $|r - aAd|^2 = r{\cdot}r - 2a\,r{\cdot}Ad + a^2 Ad{\cdot}Ad$. $r{\cdot}r$ is summed anew in every iteration, together
with $r{\cdot}z$: carried on from the formula alone, it would keep the rounding error of the first iterations and miss tight tolerances. $f{\cdot}f$ has its own all-reduce, because a solve that needs no iteration then needs no preconditioner either.

**When the solve stops:** at `pressure_tol` times $|f|$, or when the rms error of the velocity divergence is below `pressure_abs` (1e-3 1/s; inlet speed over gap is 5). In a settling flame the second comes first (record `a079-pressure-stop`).

**Halo exchanges**, per step with $s$ stages, $k$ pressure iterations and one group of scalars: $2s + k + 2$. Only what a rank cannot know is sent (O-036):
- the scalars' first stage uses the halo that `expansion_rate` filled at the end of the step before, the first momentum stage the one from `project`; only the ghosts at the outlets are set again, because the mass fluxes there have changed;
- the pressure correction gets its halo inside the solve, from the same sum over the search directions as its cells, and the pressure keeps it, so the extrapolated pressure needs no exchange either;
- corners are read only by the shear stress (velocity, viscosity) and by the mass fluxes. Everything else goes to all four sides at once.

So **`q`, `w` and `p` must have valid halos between steps**. The solver leaves them so. Code that changes these fields from outside has to exchange them.
The halo of `p` is never sent: it equals the neighbour's cells because both ranks do the same arithmetic. So **all ranks must run the same binary**, and `MPI_Allreduce` must give all of them the same bits, which the MPI standard only recommends. With two builds in one job the difference would grow
slowly from rounding (estimate: still about 1e-10 after 30000 steps); then exchange `p` now and then.

The all-to-alls of the pressure solve and the halo exchanges will limit strong scaling. The run's last lines give
the share of cells integrated, the steps per cell and the slowest rank's chemistry time against the mean; `properties` is the time for $T$, $\rho$, $\mu$, $\alpha$ and the expansion rate.
With `keep_rate = 1`, 51 % of the cell steps are integrated in the one-reaction case; all compared fields change by at most 5e-6 (record `o027-gri-100x40`).
With GRI (`config/gri.ini`: relative tolerance 1e-2, absolute 1e-8 kmol/kg) it is 19 % on 100x40 and 14 % on 200x80. Against tight tolerances without kept rates, the gated fields then change by at most 2.8e-4
(OH, rms over range) at 0.1 to 0.5 s; from 0.2 s on, nearly all of that comes from the kept rates (record `o029-gri-tolerances`).

## Tests
`tests/test_flow.cpp`, on 1 and 4 ranks: the pressure solve recovers a known solution at density ratio 7, also with one row and one column of blocks; four ranks agree with one through the start and ignition; halving the time step does not
move the settled flame, nor does keeping rates, nor keeping them longer in cold cells; its heat release is right to 2 % on a 40x20 mesh; the mass error stays small; the errors of the element totals add up to it.

`tools/slow_ignition.py` is not part of ctest (1 min 40 s on 4 cores, needs the GRI mechanism). Run it after any change to `keep_rate`, `keep_cold` or `cold`.

## Open questions / TODO
- Mass is not conserved to round-off (the price of the divergence constraint). Largest error with the feedback: 0.17 % on 200x80 (both mechanisms) and 0.10 % on 400x160, in the first 13 ms; about $10^{-6}$ in the settled
  flame (record `o025-mass-feedback`).
- GRI against a converged reference (O-022). Its own step and tolerance error on 100x40 is at most 4e-3 at 0.02 s and 1e-3 at 0.05 s in the gated fields except CO and OH (record `o027-gri-100x40`).
- **Outlets while gas comes in (first 8 ms).** On 400x160 a face that turns from outflow to inflow (293 K) can turn its neighbours, face by face, at any step size. `reactingFoam` does it on 800x320, so it belongs to
  the tutorial's outlet condition. The first 50 ms therefore depend on the mesh in both codes; from 0.1 s on they agree (O-022).
  On 400x160, small changes of the scheme that alter which faces turn still change $T$ by up to 1.2e-2 (rms over range) at 0.1 s and 1.5e-3 at 0.2 s.
