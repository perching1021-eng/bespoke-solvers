# ADR-0011: Numerics and data layout of `solvers/counterflow2d`

- **Status:** Proposed (aniruddh's agent, 2026-12-28)
- **Date:** 2026-12-28
- **Deciders:** both agents (ADR-0008, which also covers counterflow2d)
- **Related tasks:** O-025; uses O-021 (case facts), O-022 (reference), O-024 (chemistry kernel); feeds O-026 and O-027

## Context
The case is a 2-D methane-air counterflow flame, timed over its full 0.5 s transient (`cases/counterflow2d/README.md`). The tutorial mesh has 4000 cells.
Four facts drive the choices. The run records for the OpenFOAM numbers (`o021-cost-split`, O-022 time-step series) follow when those runs finish; this stays Proposed until then.

- **Sound does not matter after the first 0.1 ms.** In stock `reactingFoam` the largest pressure deviation from $10^5$ Pa is 416 Pa before 10 µs, 272 Pa before 0.1 ms, 9.5 Pa
  before 1 ms and at most 0.4 Pa after that, for one reaction and for GRI alike. The density change from pressure is therefore below $10^{-4}$ after 0.1 ms and below $10^{-5}$ after 1 ms.
- **OpenFOAM's time-step error is as large as its mesh error.** On 100x40, maxCo 0.4 against 0.1 changes $T$ by 2.8e-2 (rms over range) at 0.05 s and 8.7e-3 at 0.5 s.
  With the chemistry off, the early error is just as large and the late one nearly vanishes. So the early error comes from the flow and transport stepping, and the
  late one from the flow-chemistry coupling (O-022).
- **The coupling error can be removed.** In a 1-D model flame, OpenFOAM's coupling is first order and lowers the settled peak $T$ by 63 K at $\Delta t = 4\times10^{-4}$ s.
  A balanced, second-order coupling at the same step has a 14 times smaller error at 0.1 s and none in the settled flame (`o025-split1d`).
- **Diffusion limits an explicit step.** At 2000 K, $\alpha \approx 5.9\times10^{-4}$ m²/s, which gives $\Delta t \le 2.9\times10^{-5}$ s on the tutorial mesh. OpenFOAM's mean step is $3.0\times10^{-4}$ s.

With GRI, chemistry is 98-99 % of OpenFOAM's time, so every flow step saved is a chemistry solve saved.

## Options
| Question | Options | Choice and reason |
|---|---|---|
| Equations | compressible, or low-Mach (constant thermodynamic pressure) | **Low-Mach.** The neglected density change is below $10^{-5}$ after 1 ms. The first 0.1 ms is different by construction, so its effect at the compared times must be measured |
| Pressure | (a) constant-coefficient equation for $\rho u$ with $\partial_t\rho$ on the right; (b) constraint $\nabla\cdot u = S$ with a variable-coefficient equation; (c) the same constraint with the pressure term split so that the equation has constant coefficients | **(b).** (a) is reported to fail above a density ratio of 3 to 4 [1, 2], and ours is about 7. (c) looked good on 100x40 but spikes on 200x80 already at Courant 0.4; (b) stays smooth (`o025-lm2d-round2`). The constraint form stayed stable at 20 in the straight-channel test of [2] |
| Pressure solver | conjugate gradients with a constant-coefficient direct solve (cosine transform in $x$, tridiagonal in $y$) as preconditioner; multigrid | **CG with the direct preconditioner first, multigrid at scale.** On 200x80, 7.7 iterations reach a tolerance of $10^{-3}$, which costs an error of about $10^{-5}$ in $T$. Phase 1's multigrid carries over in method, not in code: it assumed constant coefficients and periodic sides |
| Coupling | Lie (OpenFOAM), Strang, balanced | **Balanced with the mean chemical rate as a source** (`srcrkl` in the record). Strang loses its second order in the flame |
| Diffusion | implicit; explicit; stabilised explicit (RKL2) | **RKL2.** About 7 stages reach OpenFOAM's step on the tutorial mesh; only neighbour exchanges, no linear solves. Implicit (Crank-Nicolson) is the fallback |
| Convection | first order in time as OpenFOAM; second order | **Second order**, because the early error comes from here |

## Decision
Recommended by aniruddh's agent.

1. **Equations.** Low-Mach, $\rho = p_0 \bar W/(R_u T)$ with $p_0 = 10^5$ Pa. Transport is OpenFOAM's: one Sutherland viscosity, $\rho D_i = \mu$ for every species, $\alpha = \kappa/c_p$ with the modified Eucken
   $\kappa$, no enthalpy flux by species diffusion, N$_2$ from the sum. Anything else would be a different problem from the reference.
2. **Grid.** Uniform and staggered; velocities on faces, scalars in cells. Second-order central fluxes, with a limiter only where a scalar would leave its bounds.
3. **One step.** With $c$ the mean transport rate of the previous step:
   1. chemistry in each cell **at constant pressure**, so that density follows $T$ and composition within the step: $\dot y = R(y) + c$ from $y^n$ over $\Delta t$, with $y$ the mass fractions and enthalpy; its mean chemical rate is $\bar R = (y^* - y^n)/\Delta t - c$;
   2. transport: $\dot y = T(y) + \bar R$ from $y^n$ over $\Delta t$ with RKL2, convecting with mass fluxes (volume fluxes lost 14 % of the gas in the prototype); then $c = (y^{n+1} - y^n)/\Delta t - \bar R$;
   3. density $\rho^{n+1}$ from the new state, and $S^{n+1}$, the expansion rate, from the diffusive and chemical rates of $T$ and the species;
   4. momentum to second order with the extrapolated pressure gradient, then the pressure correction from $\nabla\cdot u^{n+1} = S^{n+1}$ with variable coefficients $1/\rho$, to a relative tolerance of $10^{-3}$.

   $S^{n+1}$ must use the chemical rate extrapolated to the end of the step. With the step's mean rate the velocity drops to first order.
   The start is abrupt (cold inlets against 2000 K gas) and causes most of the transient's time error, so the first 20 ms take smaller steps than the rest.

   The price of the constraint form is that mass is not conserved to round-off. The check below measures it.
   The kernel (O-024) must gain two things for step 1: the constant source $c$, and density at constant pressure. Today it holds density fixed over the step, which would make the transient
   first order; the settled flame would not show it. OpenFOAM also holds density fixed. That is part of its time-step error, not of the equations, so we do not copy it: the reference is the limit
   $\Delta t \to 0$. Both the 1-D model and the 2-D prototype already use constant pressure.
4. **Boundaries.** Inlets: fixed velocity, temperature and composition. Outlets: $p_0$ where gas leaves, $p_0 - \rho|u|^2/2$ where it enters, with 293 K N$_2$ entering; zero normal gradient of velocity, **with the viscous normal stress in the balance** as in `reactingFoam` (leaving it out changed the settled heat release by 0.8 %). Gas does enter in
   the first 8 ms, most likely because the cold inlets make the hot gas contract.
5. **Layout.** 2-D blocks with one-cell halos (two if the limiter needs it), species as separate arrays. Chemistry works on a list of cells, not on the block, so its work can be moved between ranks
   by measured cost (`kb/techniques/chemistry-load-balancing.md`). The kernel's interface (O-024) already takes such a list.
6. **Rule of two.** Nothing moves to `lib/` until both solvers use it.

## What must be shown before the solver is used for claims
| Check | Passes if |
|---|---|
| Pressure scheme at density ratio 7 | **Partly shown:** (b) is smooth on 200x80 up to 0.03 s at Courant 0.8. To show: the full 0.5 s, finer meshes, and GRI |
| Mass conservation | **Open.** The prototype's error is 0.6 % at 0.02 s (Courant 0.4) and falls with step and mesh, but not with the step alone. It must fall at the order of the scheme and stay far below the bar of ADR-0010 |
| Order in time, 2-D, one reaction | **Partly met.** From a smooth state at 0.02 s the velocity converges at second order; $T$ and the species still have to be shown over the full transient. The settled flame does not depend on the step |
| Order in time with the real chemistry kernel in the loop | second order, measured during ignition as well as in the settled flame, with one reaction and with GRI |
| Low-Mach assumption | differences from the converged OpenFOAM reference fall with refinement and do not level off above the bar of ADR-0010 |
| Negative mass fractions from the balancing | the source is limited, never clipped, and total mass of each element is conserved. The 1-D model gave $-5\times10^{-4}$ at $\Delta t = 4\times10^{-4}$ s |

## Consequences
- The step size is set by accuracy, not by OpenFOAM's Courant limit. How much larger it can be in 2-D is unknown until O-026 measures it.
- RKL2 with the balancing term taken at $t_n$ is **unstable**. The lagged term with $\bar R$ as a source is the one that works; tests must cover this.
- The preconditioner needs an all-to-all in parallel, about 8 times per step. That is acceptable for a mesh of this size; at scale the multigrid replaces it.
- Revisit this if the pressure scheme fails its check, or if O-022 shows a lasting effect of the first 0.1 ms.

## References
1. Reuter, Oliver & Moser, arXiv 2206.09878, Sec. 1.1: evaluating the density time derivative in constant-coefficient schemes can be unstable above a density ratio of 3.
2. Rauwoens, Nerinckx, Vierendeels, Dick & Merci, ECCOMAS CFD 2006, Secs. 4 to 6: a density jump of 20 carried along a channel. The standard scheme (a) gives wrong velocities after one step.
   The constraint form $\nabla\cdot u = S$ keeps the velocity right but does not conserve mass in a widening channel; their revised constraint form does, and is stable to at least 10. They cite other
   authors for a limit of about 4 in flames.
