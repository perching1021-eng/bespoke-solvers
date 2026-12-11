# RK schemes with more imaginary-axis stability per stage

- **Category:** 3
- **Kind:** technique
- **Evidence level:** claimed (classical stability theory; nothing measured here)
- **Novelty:** established (optimised low-storage RK families, e.g. Kennedy, Carpenter & Lewis 2000; Bogey & Bailly 2004)
- **Status:** idea (after A-006)
- **Predicted gain for channel395:** steps per eddy turnover, the same at every scale, but only if the step is stability-limited at the
  accuracy bar.
  - Cost per unit time ∝ stages ÷ imaginary-axis limit.
  - RK3 (ours): $3/\sqrt3 = 1.73$. Classical RK4: $4/(2\sqrt2) = 1.41$, 18 % less. An $s$-stage scheme can reach $s-1$ on the
    imaginary axis (low order only), so 4 stages give 1.33 and 5 stages 1.25: at most ~25–30 % less.

## Idea
- Convection with centred or skew-symmetric differences has imaginary eigenvalues, so what matters is the stability interval on the
  imaginary axis per stage evaluated.
- Every third-order 3-stage RK has $\sqrt3$. Classical RK4 has $2\sqrt2$.
- Schemes with more stages and an optimised stability polynomial (low-storage $2N$ forms) widen it further.
- Each of our stages includes a projection (Poisson solve) unless [pressure-once-per-rk-step](pressure-once-per-rk-step.md) is used.
  So more stages per step also means more pressure solves per step.
- The comparison is per unit simulated time, stages included.

## When it applies (preconditions)
- The time step is set by convective stability and **not** by accuracy. A-006 tells whether that is so at the accuracy bar.
- If the statistics already degrade below the stability limit, a scheme with a larger stability region buys nothing.

## Expected gain and why
At best 18–30 % fewer stage evaluations per unit time, if [cfl-limited-time-step](cfl-limited-time-step.md) shows we are
stability-limited.

## Costs and risks
- Order and error constants change. More stages make more storage for non-low-storage forms (RK4 classic needs extra registers).
- The flow-rate forcing and the per-stage projection must be re-derived for the new coefficients.
- Unclear benefit until A-006 finishes. Ranked low.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| Spalart, Moser & Rogers 1991 | paper | our RK3 (stability $\sqrt3$) |
| Kennedy, Carpenter & Lewis 2000 | paper | low-storage RK families with optimised stability regions (compressible NS) |

## How to measure it in our code
Only after A-006:
1. If the largest accurate $\Delta t$ sits at the RK3 stability edge, implement RK4 (or a 4–5 stage low-storage scheme) behind a config
   switch.
2. Sweep $\Delta t$ to its accuracy edge.
3. Compare cost per eddy turnover at matched accuracy.

## Used in our solvers
Not used (RK3, `Channel::step`).

## References
- Spalart, Moser & Rogers (1991), *J. Comput. Phys.* 96, 297–324.
- Kennedy, Carpenter & Lewis (2000), "Low-storage, explicit Runge–Kutta schemes for the compressible Navier–Stokes equations",
  *Appl. Numer. Math.* 35, 177–219.
- Bogey & Bailly (2004), "A family of low dispersive and low dissipative explicit schemes for flow and noise computations",
  *J. Comput. Phys.* 194, 194–214.
- Kinnmark & Gray (1984), "One step integration methods with maximum stability regions", *Math. Comput. Simulation* 26, 87–92
  (the $s-1$ bound).
