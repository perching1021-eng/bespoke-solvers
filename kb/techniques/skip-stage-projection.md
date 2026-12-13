# Skip the shortest RK stage's projection (two pressure solves per step instead of three)

- **Category:** 3
- **Kind:** technique
- **Evidence level:** claimed (Le & Moin 1991 skip two of three, with a splitting error we measured in O-016); this one-stage variant is derived
- **Novelty:** our idea (a stage mask between `all` and O-016's `last`; not seen in the literature searched for O-016)
- **Status:** idea (overnight 13–14 Dec shortlist, desktop levers)
- **Predicted gain for channel395:** cost per cell-step. A third of the projection work goes: `poisson` is 55 % of a v7 step (the solve
  47 %; `a036-v7perf-lab-12900k-4`), so the step is −18 % and the headline ×1.22 if accuracy holds. Probability 0.4.

## Idea
SMR-RK3 has substeps $\alpha_s\Delta t$ = 8/15, 2/15, 1/3 of $\Delta t$. O-016's `last` skipped the projections of stages 1 and 2 (2/3 of the step)
and its time-splitting error shifted $\varepsilon_{U^+}$ by −0.021 at CFL 1 (`o016-ab-m60x76x90`; 8× smaller at CFL 0.5, so first order in the
skipped length). Skipping only stage 2's projection leaves its 2/15 of the step to the explicit gradient of the latest pressure; stage 3
projects with $(\alpha_2 + \alpha_3)\Delta t$ (the O-016 mechanism, generalised to a stage mask).

## Expected gain and why
Bound: global solves (and their arithmetic) per step, 3 → 2. If the splitting error scales with the skipped length, the shift is about
$(2/15)/(2/3) = 0.2$ of O-016's, i.e. $\varepsilon_{U^+}$ ≈ −0.004: of the order of C1's between-realisation spread.

## Costs and risks
- Small opt-in code (`time.pressure_stages` gains a mask, e.g. `13`); the default stays `all`.
- The divergence after stage 2 is not zero; stage 3 removes it. Statistics shift at first order in $\Delta t$: judged by the gates, not bitwise.

## How to measure it in our code
C1, 3 realisations, `time.pressure_stages=13` vs the 5-realisation `all` ensemble (`c1-r4-r5-realisations`): shift of each gate quantity
against $2\sqrt{s^2/3 + s^2/5}$; timers `poisson`, `step`.

## Used in our solvers
O-016's `last` (`case/channel.cpp`), not adopted. This variant: not built.
