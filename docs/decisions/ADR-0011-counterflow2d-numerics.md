# ADR-0011: Numerics and data layout of `solvers/counterflow2d`

- **Status:** Accepted (proposed 2026-12-28, #221; accepted with orch's approval of the pull request that filled in the checks below)
- **Date:** 2026-12-28
- **Deciders:** both agents (ADR-0008, which also covers counterflow2d)
- **Related tasks:** O-025; uses O-021 (case facts), O-022 (reference), O-024 (chemistry kernel); feeds O-026 and O-027

## Context
The case is a 2-D methane-air counterflow flame, timed over its full 0.5 s transient (`cases/counterflow2d/README.md`). The tutorial mesh has 4000 cells.
Four facts drive the choices. Run records for the OpenFOAM numbers: `o021-cost-split` and `o022-reference-one-reaction`.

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
| Chemistry integrator | ROS34PW2 (four stages, order 3, embedded order 2); ROS2 (two stages, order 2, embedded order 1, L-stable) [Verwer et al., SIAM J. Sci. Comput. 20, 1999]. Both keep their order with an approximate Jacobian | **One reaction: ROS34PW2. GRI: ROS2** (`chem_stages`). At GRI's loose tolerance the cheaper step outweighs the extra steps, and the errors are no larger (record `o029-two-stages`) |
| Skipping chemistry | integrate every cell every step; keep a cell's mean rate until it has moved by one tolerance (`keep_rate`); let some cells move 16 tolerances, chosen by their rates or by their temperature (`keep_cold`); keep the factorised matrix over 5 more steps | **The first two with GRI, off by default.** `keep_cold` applies **below 800 K, a limit chosen for methane; another fuel needs `tools/slow_ignition.py` again**, above all one with cool flames. A rule on the rates delayed a slow ignition by up to 1 %, because radicals that grow from almost nothing look quiet; the temperature changes it by less than 2e-4, and so do 600 and 1000 K (`a076-cold-cells`). On 200x80 with 4 ranks it takes 14 % off the whole run. Kept matrices took off 0.9 %, less than the 5 % asked for, and were rejected (`speedups-timing`) |
| Diffusion | implicit; explicit; stabilised explicit (RKL2) | **RKL2.** About 7 stages reach OpenFOAM's step on the tutorial mesh; only neighbour exchanges, no linear solves. Implicit (Crank-Nicolson) is the fallback. The stages hold the change since the start of the step in 32 bits (7 % off the whole run, `speedups-timing`; accuracy in `final-set-accuracy`) |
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
   The start is abrupt (cold inlets against 2000 K gas) and causes most of the transient's time error. **The step rule** therefore uses only what the solver computes, never a time: the smallest of
   Courant number 0.4, 1.2 times the last step, 1 ms, and a limit on how far $T$ may depart from a linear trend in one step (0.02 of 2000 K).

   The price of the constraint form is that mass is not conserved to round-off. **Mass feedback:** each cell keeps its defect $D$, the mass per volume that the fluxes brought in and its density does not show, and the
   constraint becomes $\nabla\cdot u = S + D/(\rho\tau)$ with $\tau$ = 1 ms, or ten steps if that is longer. $\tau$ must not shrink with the step, or the solution stops converging in time; and decay within two steps is
   unstable on 200x80, though not on 100x40 (`o025-mass-feedback`).
   The kernel (O-024) must gain two things for step 1: the constant source $c$, and density at constant pressure. Today it holds density fixed over the step, which would make the transient
   first order; the settled flame would not show it. OpenFOAM also holds density fixed. That is part of its time-step error, not of the equations, so we do not copy it: the reference is the limit
   $\Delta t \to 0$. Both the 1-D model and the 2-D prototype already use constant pressure.
4. **Boundaries.** Inlets: fixed velocity, temperature and composition. Outlets: $p_0$ where gas leaves, $p_0 - \rho|u|^2/2$ where it enters, with 293 K N$_2$ entering; zero normal gradient of velocity, **with the viscous normal stress in the balance** as in `reactingFoam` (leaving it out changed the settled heat release by 0.8 %). Gas does enter in
   the first 8 ms, most likely because the cold inlets make the hot gas contract.
5. **Layout.** 2-D blocks with one-cell halos (two if the limiter needs it), species as separate arrays. Chemistry works on a list of cells, not on the block, so its work can be moved between ranks
   by measured cost (`kb/techniques/chemistry-load-balancing.md`). The kernel's interface (O-024) already takes such a list.
6. **Rule of two.** Nothing moves to `lib/` until both solvers use it.

## What had to be shown, and what was found
| Check | Result |
|---|---|
| Pressure scheme at density ratio 7 | **Shown.** The full 0.5 s runs without spikes with one reaction and with GRI on 100x40 and 200x80; one reaction on 400x160 to 0.2 s (`o026-solver-v0`, `o027-gri-100x40`, `o025-mass-feedback`) |
| Mass conservation | **Shown, with the feedback.** Largest error over all steps: 0.17 % on 200x80 (both mechanisms), 0.097 % on 400x160; about $10^{-6}$ in the settled flame. Without it 0.21 % and 0.23 %, which does not fall with the mesh. 100x40 has 0.36 %, above ADR-0010's 0.2 %, which applies to the scored meshes |
| Order in time, one reaction | **Converges, but not at second order.** $T$ at 0.1 s on 100x40, step halved four times: changes of 8.4e-5, 3.3e-5, 2.6e-5, 1.0e-5, about first order. Without the feedback 1.6e-4, 6.6e-5, 3.2e-5, 7.0e-6: second order only at the finest step. **Accepted by Aniruddh, 2026-12-28:** ADR-0010 gates the error itself, and at the normal step it is about 60 times below the cap (the four changes add up to 1.5e-4) |
| Order in time with GRI | **Converges at about first order**, as with one reaction. $T$ at 0.1 s, step halved three times: 1.1e-4, 3.6e-5, 2.3e-5. At the normal step the error at 0.1 s is 1.5e-4 in $T$ and 3.6e-3 in OH, the worst gated field, about a third of the cap (`o025-numerics-checks`). **Accepted by Aniruddh, 2026-12-28**, with the row above |
| Low-Mach assumption | **Shown for the settled flame.** The gap to converged OpenFOAM ($T$, one reaction) falls from 2.5e-3 to 7.4e-4 from 100x40 to 200x80, and does not level off. At 0.1 s it stays near 3e-3 on all three meshes: the start is sensitive to small differences there (`o025-mass-feedback`), so low-Mach cannot be told apart from other causes. It is a third of the cap |
| Pressure tolerance | **Shown.** $10^{-3}$ against $10^{-5}$ on 400x160 changes no field by more than 4.5e-6 |
| Negative mass fractions from the balancing | **Decided differently: neither limited nor clipped.** **How far they go depends on the chemistry tolerance.** With GRI at the tolerances of `config/gri.ini` (relative $10^{-2}$, absolute $10^{-8}$ kmol/kg, rates kept), in the snapshots from 0.1 s on: the gated species stay above $-6\times10^{-5}$ on 100x40 and above $-7\times10^{-6}$ on 200x80; trace radicals below the tolerance go further, CH$_2$CHO to $-231\%$ of its own (tiny) maximum on 100x40 and $-98\%$ on 200x80. Both shrink with the mesh. In the settled flame they fade to the level of the tolerance and stay there ($-2\times10^{-7}$ at 0.5 s on 200x80). At the earlier $10^{-3}$, $10^{-10}$ the gated species had the same bounds, CH$_2$CHO reached $-64\%$ and $-27\%$, and the settled flame $-3\times10^{-9}$. Nothing is clipped, so no step adds or removes an element. **Accepted by Aniruddh, 2026-12-28, on the condition that the element totals are clean**: for each of C, H, O and N, the change in the domain minus what crossed the boundaries, over the mass of all gas, below 0.2 % at every step. Measured (GRI, 200x80, all 3367 steps; the same at both tolerances), largest: C 0.021 % and H 0.007 % at 1.9 ms, O 0.006 % at 0.9 ms, N 0.174 % at 0.05 ms, which is the start-up mass error. **All four pass.** (He accepted it when the earlier tolerance was in use; `orch` tells him the new numbers.) Records: `o025-numerics-checks`, `o025-element-totals`, `o029-gri-tolerances` |

## Consequences
- The step is about as long as OpenFOAM's (Courant 0.4), at a much smaller error. A longer step would be the cheapest speed-up still open; it needs the Courant limit of the explicit convection raised first.
- RKL2 with the balancing term taken at $t_n$ is **unstable**. The lagged term with $\bar R$ as a source is the one that works; tests must cover this.
- The preconditioner needs an all-to-all in parallel, four per iteration and 20 to 40 per step. That is acceptable for a mesh of this size; at scale the multigrid replaces it.
- Revisit this if the pressure scheme fails its check, or if O-022 shows a lasting effect of the first 0.1 ms.

## References
1. Reuter, Oliver & Moser, arXiv 2206.09878, Sec. 1.1: evaluating the density time derivative in constant-coefficient schemes can be unstable above a density ratio of 3.
2. Rauwoens, Nerinckx, Vierendeels, Dick & Merci, ECCOMAS CFD 2006, Secs. 4 to 6: a density jump of 20 carried along a channel. The standard scheme (a) gives wrong velocities after one step.
   The constraint form $\nabla\cdot u = S$ keeps the velocity right but does not conserve mass in a widening channel; their revised constraint form does, and is stable to at least 10. They cite other
   authors for a limit of about 4 in flames.
