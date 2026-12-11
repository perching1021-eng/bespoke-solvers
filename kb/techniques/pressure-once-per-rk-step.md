# One pressure solve per time step instead of one per RK stage

- **Category:** 3, 2
- **Kind:** technique
- **Evidence level:** claimed (papers; full texts not read, secondary descriptions only)
- **Novelty:** established (Le & Moin 1991, used in several RK3 fractional-step codes)
- **Status:** idea
- **Predicted gain for channel395:** two of the three Poisson solves per step are removed, with their 8 all-to-alls.
  - On the laptop at 2 ranks, `poisson` is 32 % of a step (run record `runs/2026-12-11-aniruddh-o006-halves-new-scheme`), so the
    saving is about 21 %.
  - At the target scale ($p = 10^3$–$10^4$) the all-to-all transposes inside `poisson` take a larger share (CLAUDE.md rule 10;
    `bench/model/project.py`), so the saving is about 25–40 %. That range is an estimate until A-003's `transpose` timer and O-013's
    projection exist.
  - Attacks: messages, bytes over the network, global synchronisation.

## Idea
Our RK3 step projects after every stage: three FFT/tridiagonal Poisson solves with 4 all-to-alls each.

Le & Moin (1991) keep the stages, but at the intermediate stages they use the pressure gradient of the previous time step (a first-order
estimate) instead of solving for it. Only the final stage solves the Poisson equation and projects. The intermediate velocities are then
not exactly divergence-free, with an $O(\Delta t)$ error. The end-of-step velocity is divergence-free to round-off.

The secondary descriptions found report about 40 % time savings for their semi-implicit RK3 at comparable accuracy. Sanderse & Koren
(2012) analyse the order of accuracy of explicit RK projection methods: velocity keeps the classical order, pressure is generally lower.
Their analysis is the reference for how much accuracy the cheaper variants give up.

## When it applies (preconditions)
- A multistage scheme with a projection per stage, where the Poisson solve is a large share of the step. At scale it is our most
  communication-heavy phase.
- The accuracy bar is set by spatial (LES) error rather than temporal error. That holds here (ε of $v'$, $w'$ is 0.15–0.2).

## Expected gain and why
Amdahl on the `poisson` fraction: saving $\approx \tfrac23 f_\text{poisson}$. On the laptop, $f = 0.32$ gives 0.21. At the target scale
$f$ grows with the transpose cost, so 0.25–0.40.

It **compounds** with [cfl-limited-time-step](cfl-limited-time-step.md) only if the larger $\Delta t$ survives the extra splitting
error: the stale pressure gradient makes the $O(\Delta t)$ error larger at larger $\Delta t$. Test the two together.

## Costs and risks
- Accuracy: the divergence error at intermediate stages feeds the convection term. Near-wall statistics, the flow-rate forcing (applied
  per stage today) and the energy-conserving convection (A-001) may degrade.
- The ADR-0007 gate decides.
- Low effort: the RK loop skips `project` at stages 1–2 and adds $-\Delta t\,\alpha_k \nabla p^{n}$ explicitly. The A/B can be a config
  switch.
- Variants to compare:
  - (a) Le & Moin: stale $\nabla p$;
  - (b) no pressure gradient at intermediate stages;
  - (c) extrapolated $\nabla p$, $2p^n - p^{n-1}$.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| Le & Moin (1991) | paper | RK3 fractional step, pressure only at the final substep; ~40 % saving reported (secondary source) |
| CaNS | `src/main.f90` @ 494a2419 | projects every RK3 substep (the conservative choice; contrast) |

## How to measure it in our code
1. Add a config switch `time.pressure_stages = all | last`.
2. A/B from the developed field at the same $\Delta t$ (and at A-006's largest accurate $\Delta t$).
3. Compare ε, Re_τ and σ from the halves (ADR-0007), plus the `poisson` and `transpose` timers.
4. Re-rank with the projected fractions at $p = 10^3$.

## Used in our solvers
Not used. `Channel::step` projects at every stage.

## References
- H. Le and P. Moin (1991), "An improvement of fractional step methods for the incompressible Navier–Stokes equations",
  *J. Comput. Phys.* 92, 369–379. doi:10.1016/0021-9991(91)90215-7.
- B. Sanderse and B. Koren (2012), "Accuracy analysis of explicit Runge–Kutta methods applied to the incompressible Navier–Stokes
  equations", *J. Comput. Phys.* 231, 3041–3063.
