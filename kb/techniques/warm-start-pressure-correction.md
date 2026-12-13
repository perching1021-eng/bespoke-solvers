# Warm-started pressure correction: one V-cycle per solve from the previous step's $\phi$

- **Category:** 2 (linear solvers), 3 (time integration)
- **Kind:** technique
- **Evidence level:** claimed (an initial guess from the previous time level is textbook; incremental pressure in Tegze & Tóth, arXiv 1309.7128); our cycle data from A-012/A-015
- **Novelty:** established idea; untested for our accuracy gates
- **Status:** **rejected** (A-040 step 1, 2026-12-13; record `a040-step1-probe-rejected`).
  - **Setup.** The probe (`poisson.mg_probe`, branch `aniruddh/A-040-probe`) measured, before each cold stage solve, $\lVert r - L g\rVert / \lVert r\rVert$. It ran 400 steps on a developed v7 field (40x50x48, the end of a037's C1-395b window run).
  - **The guess proposed here** (same stage, a step earlier) gives a median of **0.547** (q25–q75 0.51–0.81; stages 0/1/2: 0.86/0.52/0.53), and best-scaled 0.523. The smallest of 1197 is 0.41.
  - **The rule.** The pre-registered cut was 0.12, one cold V(2,1) cycle's contraction. One warm cycle would leave about 0.066 against two cold cycles' 0.014.
  - **A-012's guess** (the previous solve) gives 2.9: worse than zero, as A-012 found. Its best-scaled floor is 0.81.
  - **Reading.** The stage increments are splitting-error corrections that decorrelate within a step. Shrinking the increment itself (O-016's extrapolated pressure guess) is a different lever.
  - **Earlier evidence**, also negative: A-012 measured the existing warm starts (`poisson.mg_guess previous` / `scaled`: the previous **stage's** increment, optionally scaled) as **worse than zero**, 1.67 cycles
  to tol $10^{-1}$ against 1.00 (`a012-mg-round3-m60x76x90-lab-12900k-2`; [halo-only-multigrid-pressure](halo-only-multigrid-pressure.md)).
- **Predicted gain for channel395:** if one warm V(2,1) cycle reaches what two cold ones do, then at $3\cdot10^5$–$10^6$ ranks every multigrid
  count halves: **−49 % messages, −49 % neighbour rounds, −50 % group collectives (−44 to −45 % critical-path rounds), −36 %
  network bytes** per step
  (`a037-comm-counts-v9`). Compute in the solve also halves (the solve is 44 % of the x16 step, `a029-v5perf-lab-12900k`).

## Idea
Each RK stage solves for the pressure increment $\phi$ and then sets $p \mathrel{+}= \phi$. Today $\phi$ starts at 0 every solve (A-023
relies on that to skip the first exchange) and gets 2 fixed V(2,1) cycles. At about 0.12 per cycle (`a015-agg-tests-lab-12900k-2`), that
is $\approx 1.4\cdot10^{-2}$ of the initial residual.

Start instead from $\phi$ of the same stage one step earlier. If that guess leaves an initial residual $r_0^\text{warm} \le 0.12\,r_0^\text{cold}$,
one cycle gives at least the two-cycle residual. Variant: extrapolate from two steps back.

## When it applies (preconditions)
- $\phi$ varies slowly from step to step relative to its size: fixed $\Delta t$ or slowly adapting, same RK stage coefficients.
- Fixed-cycle operation (no tolerance check, so no extra reductions are added).
- **The guess must beat zero.** It did not for the previous stage's increment (A-012), which suggests $\phi$ decorrelates within a
  stage. The same stage one step back, with the same RK coefficient, is the remaining hope, with a low prior.
- The accuracy gates (ADR-0003) must still pass. ADR-0009 measured that one cold cycle moves $U^+$, $\overline{uv}^+$ and $Re_\tau$ (Welch $t$ −3.5 to −4.1, `a012-spread-m60x76x90`). So the warm residual ratio decides, and it must be measured first.

## Expected gain and why
- **Bound:** every multigrid message, round, agglomeration collective and byte, plus half the solve's compute.
- **Before → after per step at $10^6$:**
  - strong: messages 2 152 → 1 096, rounds 1 076 → 548, group collectives 102 → 51;
  - weak: 2 728 → 1 384, 1 364 → 692, 102 → 51.
- The 3 mean-shift reductions stay (one per solve).

## Costs and risks
- **Accuracy is the risk.** The cheapest discriminating experiment logs $\lVert r_0^\text{warm}\rVert / \lVert r_0^\text{cold}\rVert$ per stage over a few hundred steps of the v7 case. If the ratio is clearly above 0.12, stop: the technique cannot match two cold cycles.
- **Memory:** 3 extra fields (one $\phi$ per stage), or 1 if the stages share a guess scaled by the stage coefficient.
- Loses A-023's first-exchange skip on the finest level (1 of 8 exchanges on one level).
- Restart files must carry the guess, or the first step after a restart is cold (harmless).

## Where seen
| Code | Where | Notes |
|---|---|---|
| Tegze & Tóth (GPU multigrid, arXiv 1309.7128) | incremental pressure $p^{n+1} = p^n + \delta p$ | the solve is for the increment |
| most projection codes | previous pressure as initial guess | for iterative solves to a tolerance |

## How to measure it in our code
1. Initial-residual ratio, warm vs cold, logged in a short v7 run (a few hundred steps, no accuracy gates yet) (`poisson.mg_tol 0`, a new `poisson.mg_warm 1`).
2. If ≤ 0.12, run the ADR-0003 accuracy gates with `mg_max_cycles 1` warm against the v7 accuracy record, and do mpicount and perf on d1/lab-4.

## Used in our solvers
- `poisson.mg_guess zero|previous|scaled` (A-012; `MgOptions::warm`): `previous` / `scaled` start from the previous solve, i.e. the
  previous **stage**, and measured worse than zero.
- The same-stage, previous-step guess: measured with the probe only (`poisson.mg_probe`, one stored $\phi$ per stage, branch `aniruddh/A-040-probe`, not merged), rejected.
- `pressure_stages=last` has its own `pressureGuess` (O-016), which is not this.

## References
- G. Tegze, G. Tóth, arXiv 1309.7128 (GPU multigrid; incremental pressure $p^{n+1} = p^n + \delta p$; full text not read). https://arxiv.org/pdf/1309.7128
- ADR-0009 amendment (2 fixed cycles; one cold cycle shifts the statistics), PR #75.
