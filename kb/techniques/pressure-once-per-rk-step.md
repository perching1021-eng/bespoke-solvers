# One pressure solve per time step instead of one per RK stage

- **Category:** 3, 2
- **Kind:** technique
- **Evidence level:** claimed (papers; full texts not read, secondary descriptions only)
- **Novelty:** established (Le & Moin 1991, used in several RK3 fractional-step codes)
- **Status:** experiment O-016 (PR #56): built and measured. **Not adopted at matched accuracy.** `last`'s shift at CFL 1 is a time-splitting
  error. It matches `all` only at CFL ≲ 0.6, where it costs 12–30 % more per simulated time on a desktop and is within ±12 % at
  $10^3$–$10^5$ ranks (see Results). Orch's full gate set at CFL 1 (590, 90x114x135) is still running, 2026-12-12.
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

## Results (O-016, 2026-12-12)
- **Communication, measured** (records `o016-mpicount-all` / `-last`, 60x76x90, np 4, per step):

  | | `all` | `last` |
  |---|---|---|
  | all-to-alls | 12 | 4 (exactly) |
  | all-to-all bytes | | ÷ 3 |
  | halo exchanges | 10 | 6 |
  | halo bytes | | × 0.65 |
  | global reductions | | unchanged |

  Projection with only this measured communication, compute as built: +55 % strong / +50 % weak at $10^4$ ranks over the solver as
  built (`results/o016/project_measured.py`; PROJECTED, network ASSUMED).
- **(c) extrapolated $\nabla p$: rejected, only conditionally stable.**
  - Stock mesh: NaN at $\Delta t$ 0.3 (CFL ≈ 0.85), stable at 0.15.
  - 60x76x90 at `time.cfl` 1.0: the CFL overshoots to 1.35–1.6 and the adaptive $\Delta t$ collapses from 0.19 to 0.10 within 400 steps.
- **(b) no pressure gradient at intermediate stages (`zero`): rejected.** Record `o016-ab-m60x76x90`: four quantities outside
  $2\sigma_\text{comb}$ of `all`; $-\overline{u'v'}^+$ error 0.015 → 0.065.
- **(a) Le & Moin, stale $\nabla p$ (`previous`): passes ADR-0003, but fails the pre-registered A/B on $U^+$.**
  - ε 0.050 → 0.029, a shift of 2.6 times the $2\sigma_\text{comb}$ tolerance (about $5\sigma_\text{comb}$), towards the DNS; $\mathrm{Re}_\tau$ 399.7 → 391.1 (DNS 392.2). The other quantities are
    within $2\sigma_\text{comb}$.
  - A same-build `all` rerun reproduces the reference to ≤ 0.003, so the shift is real. It also allows a 5 % larger mean $\Delta t$ at
    CFL 1.
  - The shift is a temporal splitting error that cancels part of the coarse mesh's error (next items).
- **The CFL-1 shift is a time-splitting error** (record `o016-cfl05-m60x76x90`). At `time.cfl` 0.5:
  - `all` hardly moves ($U^+$ 0.050 → 0.048, $\mathrm{Re}_\tau$ 399.7 → 399.1): it is time-converged at CFL 1;
  - the `last` − `all` shift falls about 8× ($U^+$ −0.021 → −0.003, $\mathrm{Re}_\tau$ −8.6 → −1.1).
- **Largest accurate CFL ≈ 0.6** (record `o016-cfl-scan-m60x76x90`; shift against `all` at CFL 1):

  | `time.cfl` | ε$U^+$ shift | $2\sigma_\text{comb}$ | $\mathrm{Re}_\tau$ shift | A/B |
  |---|---|---|---|---|
  | 1.0 | −0.0207 | 0.0047 | −8.6 | fail |
  | 0.75 | −0.0104 | 0.0047 | −4.2 | fail (4.4σ) |
  | 0.6 | −0.0026 | 0.0045 | −1.0 | pass |

  The shift goes roughly as $c^{2.5\text{–}3}$ down to 0.6, then sits in the noise.
- **Compute, measured** (records `o016-timers-{all,last}-{stock,x4,x16}-m60x76x90-lab-12900k-2`, idle lab desktop, np 1/2/4):
  - the `poisson` timer falls by exactly 3×;
  - the step falls by 22–33 %: last/all = 0.78 / 0.75 / 0.71 on stock and 0.75 / 0.70 / 0.67 on x16 (np 1 / 2 / 4).
- **Cost at matched accuracy** (`last` at CFL 0.6 against `all` at CFL 1, per unit of simulated time):
  - **desktop (measured):** (0.67–0.78)/0.6 = **1.12–1.30**, i.e. slower;
  - **target scale (PROJECTED, network ASSUMED):** the O-016+ projection × 0.6, against `all`:
    - strong $10^3$/$10^4$/$10^5$: 0.73/0.46/0.34 against 0.77/0.44/0.31;
    - weak: 0.71/0.60/0.47 against 0.70/0.59/0.45 (× pimpleFoam).
  - **A wash (±12 %).** The saved solves are paid back in steps.
- **Lesson:** a projection-method splitting can only be judged at matched accuracy, here a matched time-step error. The per-step saving
  measured as predicted; the accuracy cost decided the result. Secondary sources' "comparable accuracy" held only at a reduced CFL.
- Where it still pays: whenever something else already caps $\Delta t$ at CFL ≲ 0.6 (a stiffer SGS model, viscous stability on a finer
  mesh). Then `last` costs no extra steps and is a pure 22–33 % (desktop) to 50–70 % (projected at scale) per-step gain.
- Secondary sources reported "comparable accuracy" for this splitting. On our LES at CFL 1 the change is measurable.

## Multigrid route (A-037, 2026-12-13): counts at $3\cdot10^5$–$10^6$ ranks
On the halo-only multigrid (ADR-0009), `pressure_stages=last` would remove 2 of 3 solves per step:
- **−65 % messages and neighbour rounds**;
- **−66 % agglomeration collectives**;
- global all-reduces 7 → 3;
- **−48 % network bytes** (`a037-comm-counts-v9`).

That is the largest single count reduction on the list. The status above still holds: at the v7 operating point (CFL about 1) the
time-splitting error moves $U^+$, and matching accuracy needs CFL ≲ 0.6, which costs more steps than the saved solves.

Not re-proposed. Re-open only if a scheme removes the splitting error at CFL 1.

## Used in our solvers
`time.pressure_stages = all | last` and `time.pressure_guess = previous | extrapolated | zero` (O-016, PR #56). The default stays
`all`; `Channel::step` projects at every stage unless `last` is set. Use `last` only with `time.cfl` ≤ 0.6 (above that it fails the A/B).

## References
- H. Le and P. Moin (1991), "An improvement of fractional step methods for the incompressible Navier–Stokes equations",
  *J. Comput. Phys.* 92, 369–379. doi:10.1016/0021-9991(91)90215-7.
- B. Sanderse and B. Koren (2012), "Accuracy analysis of explicit Runge–Kutta methods applied to the incompressible Navier–Stokes
  equations", *J. Comput. Phys.* 231, 3041–3063.

**Variant (13 Dec):** skip only stage 2's projection (2/15 of the step) — [skip-stage-projection](skip-stage-projection.md).
