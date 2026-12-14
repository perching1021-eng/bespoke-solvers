# Run at the stability-limited time step (CFL-adaptive $\Delta t$)

- **Category:** 3
- **Kind:** technique
- **Evidence level:** verified (A-006 sweep, run records `a006-dt0-3`, `-4`, `-5`; A-007 `a007-cfl1-0`, `a007-cfl1-2`,
  `a007-cfl-every-cost`); CaNS source read
- **Novelty:** established (standard in FFT/finite-difference DNS codes, e.g. CaNS)
- **Status:** adopted (A-007). `time.cfl = 1.0`, re-checked every step, is the rule for scorecard and hold-out runs. The fixed
  $\Delta t = 0.3$ (A-006) is mesh-dependent: accurate on 40x50x30 and 40x50x60, not on 80x50x60 (max CFL 2.1, `a008-x2z2-dt03` vs
  `-dt017`). `time.cfl = 1.0` is converged on 40x50x30 and 40x50x60 (`a007-cfl1-0`, `t017-z2-dt015`)
- **Predicted gain for channel395:** fewer steps per eddy turnover. Every phase of a step scales together, so the gain is the same at
  every scale and on every machine (CLAUDE.md rule 10).
  - Going from $\Delta t = 0.2$ to $0.4$ saves 50 % of time-to-solution.
  - ADR-0005 counts $\Delta t$ fairly: cost per eddy turnover at matched accuracy.
  - Bounded by accuracy, not stability, once the CFL nears the RK3 limit.

## Idea
Our solver runs at the OpenFOAM tutorial's fixed $\Delta t = 0.2$. Its logged convective CFL is $\Delta t \max \sum_i |u_i|/\Delta x_i$ (the
same sum form as CaNS's `chkdt`). It is 0.55–0.75 with WALE and up to 0.92 without SGS (run records `runs/2026-12-11-aniruddh-o006-halves-new-scheme` and
`runs/2026-12-11-aniruddh-o007-ours-nosgs`).

Every 3-stage, third-order explicit RK scheme has the stability polynomial $1 + z + z^2/2 + z^3/6$. For centred (skew-symmetric)
convection the eigenvalues are imaginary, $z = i\omega\Delta t$, and $|R(i y)|^2 = 1 - y^4/12 + y^6/36 \le 1$ holds for
$y^2 \le 3$. So the limit is $\mathrm{CFL} \le \sqrt3 \approx 1.73$, and we use about 40 % of it.

**CaNS** recomputes $\Delta t = \mathrm{cfl}\cdot\sqrt3/\max\sum_i|u_i|/\Delta x_i$ every few steps, with `cfl = 0.95` in its
turbulent-channel examples. That is a sum-form CFL of about 1.65, 2.2–3× ours. The technique:
1. Find the largest $\Delta t$ (or target CFL) at which the statistics stay within the accuracy bar.
2. Adapt $\Delta t$ to that target CFL at run time, so it follows the flow rather than a hand-picked constant.

## When it applies (preconditions)
- The step is limited by convective stability, not by diffusion and not by accuracy.
- Diffusion: our explicit viscous limit is about $\Delta t \approx 2$–3 on this mesh. The estimate is
  $4\nu(\Delta x^{-2} + \Delta y_\text{min}^{-2} + \Delta z^{-2}) \approx 0.9$ against the RK3 real-axis bound $\approx 2.5$. CaNS's
  conservative rule $1.65\,\Delta_\text{min}^2/(12\nu)$ gives 0.63. So diffusion only binds near $\Delta t \approx 0.6$, and only by
  CaNS's rule.
- At the Re_τ 590 hold-out, or with finer wall spacing, it binds earlier. Then IMEX with implicit wall-normal diffusion (tridiagonal
  in $y$, KMM/CaNS option) moves it.
- Accuracy: the time error must stay small against the LES spatial error. That error is large here (ε of $v'$ and $w'$ is 0.15–0.2),
  so there is room.

## Expected gain and why
- Steps per eddy turnover scale as $1/\Delta t$, so all bounds (bytes, flops, messages, synchronisations) shrink together.
- $\Delta t$ 0.2 → 0.4 halves time-to-solution. 0.2 → 0.33 (mean CFL ≈ 1.1) saves 40 %.
- An adaptive $\Delta t$ costs one global max per check. We already do one per step for the CFL in the log, so it costs nothing extra.

## Costs and risks
- Accuracy is the risk: phase errors and dissipation of the RK3 scheme near its stability limit. A-001's energy-conserving convection
  helps, since RK3 adds only weak dissipation on the imaginary axis.
- The SGS term (WALE) is explicit and grows the real part of the spectrum.
- Adaptive $\Delta t$ breaks bitwise restart only if the restart does not store $\Delta t$; store it.
- The statistics must weight samples by time, not by count, once $\Delta t$ varies. Today `stats.every` is in steps.
- Fairness: pimpleFoam's tutorial $\Delta t$ is also a choice. The "tuned OpenFOAM" variant (O-007 follow-up) should try a larger
  $\Delta t$ too (PIMPLE allows Co > 1 with outer correctors).

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| CaNS | `src/chkdt.f90:chkdt` @ 494a2419 | `dtmax = sqrt(3.)/dti` with `dti = max(u/dx + v/dy + w/dz)` (sum form, all three staggered locations); viscous `1.65/12/visc*dlmin**2` |
| CaNS | `src/main.f90` @ 494a2419 (lines 450, 538) | `dt = merge(dt_f, min(cfl*dt_cfl, dtmax), dt_f > 0.)`, re-checked every `icheck` steps; examples use `cfl = 0.95` |

## How to measure it in our code
A-006 restarts from the developed field ($t = 4000$) at $\Delta t \in \{0.3, 0.4, 0.5\}$. Each run discards 500 time units, averages
over 2000, and compares $\varepsilon_q$ and $\mathrm{Re}_\tau$ with the $\Delta t = 0.2$ reference, within $2\sigma$ from the halves.
Time per step does not change, so the gain is $\Delta t/0.2$ exactly. No timing run is needed.

## Measured (A-006)
Restarted from the developed field. WALE, 40 x 50 x 30, ~15.5 eddy turnovers per run, compared with the $\Delta t = 0.2$ reference
(o006-halves-new-scheme).

| $\Delta t$ | max CFL | $\mathrm{Re}_\tau$ (h1, h2) | profile errors vs the reference |
|---|---|---|---|
| 0.2 | 0.75 | 390.6 (391.0, 390.2) | reference |
| 0.3 | 1.23 | 390.7 (390.4, 390.9) | all five within $2\sigma$ |
| 0.4 | 1.65 | 386.5 (386.0, 387.1) | $\varepsilon_{U^+}$ shifts (0.027 → 0.017), the rest within $2\sigma$ |
| 0.5 | 1.86 | 383.4 (383.0, 383.9) | $U^+$ and $v'^+$ (0.152 → 0.175) outside |

The time error stays below the statistical spread up to a max CFL of ~1.2 and grows quickly after that. All runs were stable.
A fixed step does not transfer in general: on 80x50x60, $\Delta t = 0.3$ (max CFL 2.1) is outside $2\sigma$ of $\Delta t = 0.17$
(`a008-x2z2-dt03` vs `-dt017`). On 40x50x60, $\Delta t = 0.3$ (max CFL 0.93–1.51, mean 1.11) stays within $2\sigma$ of $\Delta t = 0.15$
(`t017-z2-dt015`). An earlier comparison with $\Delta t = 0.2$ on that mesh looked like a failure, but 0.2 turned out to be the outlier
of the series (below).

## Measured (A-007, CFL-adaptive)
$\Delta t = C/\max\sum_i|u_i|/\Delta x_i$, the same start and window as A-006, judged against `a006-dt0-3`.

| target $C$ | check every | mean $\Delta t$ (min–max) | $\mathrm{Re}_\tau$ (h1, h2) | profile errors vs $\Delta t = 0.3$ |
|---|---|---|---|---|
| 1.0 | 1 step | 0.295 (0.194–0.370) | 389.9 (389.4, 390.4) | all five within $2\sigma$ |
| 1.2 | 1 step | 0.356 (0.240–0.468) | 388.7 (390.1, 387.4) | $\varepsilon_{U^+}$ outside (0.029 → 0.023) |

- **The target is the time-mean, not the peak.** At fixed $\Delta t = 0.3$ the max CFL fluctuates (mean 1.01, range 0.87–1.23).
  An adaptive step pins it at $C$ all the time, so $C = 1.2$ is closer to a fixed 0.36 than to 0.3.
- **Check every step.** The max CFL drifts 15–20 % within 10 steps, so a 10-step check at $C = 1.2$ reached 1.45. One check (a sweep plus
  one global max) costs 87 µs, ~1 % of a step on the laptop (`a007-cfl-every-cost`).
- **40x50x60** (the likely scorecard mesh; same start for every run, `t017-z2-dt015`): fixed $\Delta t$ 0.15 / 0.2 and `time.cfl` 0.8 /
  1.0 (mean $\Delta t$ 0.219 / 0.272) give $\mathrm{Re}_\tau$ 403.0, 405.4, 404.1, 402.0, with 8-batch uncertainties of 0.8–1.4: no
  trend with $\Delta t$. Against $\Delta t = 0.15$, `time.cfl` 0.8 and 1.0 are within $2\sigma$ for all five quantities, and fixed
  0.2 is *outside* on $U^+$. That is a false alarm of the two-halves $\sigma$, which has one degree of freedom.
- On the stock mesh the gain over a well-chosen fixed step is zero (mean $\Delta t$ 0.295 vs 0.3). The gain is transfer: the same
  rule is accurate on other meshes and at the hold-outs without a per-case $\Delta t$ sweep.

## Used in our solvers
`solvers/channel395`: fixed $\Delta t$ (`time.dt`, 0.3 since A-006) or CFL-adaptive (`time.cfl`, `time.cfl_every`, `time.dt_max`;
A-007), with time-weighted statistics and $\Delta t$ in `restart.txt` (bitwise continuation).

## References
- CaNS: Costa, P. (2018), "A FFT-based finite-difference solver for massively-parallel direct numerical simulations of turbulent flows",
  *Comput. Math. Appl.* 76, 1853–1862. Source: github.com/CaNS-World/CaNS @ 494a2419.
- Spalart, Moser & Rogers (1991), *J. Comput. Phys.* 96, 297–324 (the low-storage RK3 we use).

## What limits Δt on the v7 mesh (overnight 13–14 Dec, desktop levers)
- **Convective accuracy, not stability.** SMR-RK3 with second-order central convection is stable to a CFL sum of $\sqrt3 \approx 1.73$; we run
  at 1.0 because 1.2 moved $\mathrm{Re}_\tau$ by −2 and $\varepsilon_{U^+}$ by 0.006 on the stock mesh (`a007-cfl1-2`). That test used the old
  code, the centre statistic and the half-window σ, which underestimates run-to-run spread (C1: `c1-r4-r5-realisations`).
- **Diffusion is not binding** (explicit, RK3 real-axis limit ≈ 2.5): $4\nu/\Delta y_\text{min}^2$ gives Δt ≤ 2.9 (ny 50), 1.3 (ny 76), 0.58 (ny 114),
  against the run Δt 0.28 / 0.18 / 0.12: a margin of 4.8–10×. **IMEX or implicit wall-normal diffusion gains nothing here** (G = 0).
- **A larger stability region gains nothing either** while accuracy binds at CFL ≈ 1 (e.g. a 5-stage RK4 costs 5/3 per step and would need
  CFL > 1.67 at equal accuracy).
- $\Delta t^+ \approx 0.9$ at C1 ($u_\tau^2/\nu \approx 3.1$): already large for wall turbulence.
- **Cheapest lever:** re-test CFL 1.2 and 1.4 on C1 against the 5-realisation CFL-1.0 ensemble (shortlist "Desktop levers", row 1).
- **Result (A-044, `a044-p1-cfl-probe`): killed.** On C1 with 3 realisations per CFL against the CFL-1.0 ensemble, CFL 1.2 shifts ε_U⁺ by −0.0037 (tolerance 0.0033) and Re_τ by −1.51 (1.50). CFL 1.4 shifts U⁺, v'⁺, uv⁺ and Re_τ. The shifts are monotone in CFL. **CFL 1.0 stays.**
