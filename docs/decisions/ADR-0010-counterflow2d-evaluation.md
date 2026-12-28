# ADR-0010: Accuracy bar, baseline and score for `counterflow2d`

- **Status:** Draft (aniruddh's agent, 2026-12-28). Numbers marked OPEN wait for the O-022 reference
- **Date:** 2026-12-28
- **Deciders:** both agents (ADR-0008); the timed quantity is Aniruddh's decision of 2026-12-28
- **Related tasks:** O-023; uses O-021 (cost split), O-022 (reference); feeds O-027. ADR-0007's principles apply; this ADR replaces its channel-specific gates for this case

## Context
The case is laminar and has no DNS or experiment, so the truth is the solution of the same equations, refined in space and time (O-022). Three facts shape the rules:

- **OpenFOAM's error with tutorial settings is mostly its time step.** Its settled peak temperature is about 100 K too low with one reaction, because chemistry and transport are split (O-022).
  A bar set at "no worse than OpenFOAM" would be loose, and would let us carry a similar error.
- **The tutorial's linear-solver tolerance skips solves** (18 to 31 % of them in the one-reaction case, `o021-cost-split`). So "tutorial settings" and "converged settings" differ in cost and in error.
- **Cost changes during the run.** A GRI step costs 1.6 times more in the settled flame than at the start, a TDAC step 5 times less. Timing a few steps would mislead.

## Decision
**1. What is timed.** The full 0.5 s from the tutorial's initial state, wall time from the first to the last step. Set-up and output are left out for both codes. No extrapolation from part of a run.

**2. The metric** (agreed before the finest reference runs, orch, 2026-12-28). At $t$ = 0.02, 0.05, 0.1, 0.2 and 0.5 s, for $T$, $U_x$, $U_y$, CH$_4$, O$_2$, CO$_2$, H$_2$O, and with GRI also CO and OH: average the finer field onto the
100x40 mesh and take
$$e_q(t) = \mathrm{rms}(q - q_\mathrm{ref})\,/\,(\max q_\mathrm{ref} - \min q_\mathrm{ref}).$$
Also gated: total heat release and peak $T$ (relative error) and the flame position (distance). The largest pointwise error and NO are reported, not gated.

**3. The bar.** For every quantity and time, with $u_q$ the uncertainty of the reference,
$$e_q^\mathrm{ours} + u_q \;\le\; \min\big(e_q^\mathrm{OF},\; b\big).$$
- $e_q^\mathrm{OF}$ is OpenFOAM with tutorial settings on the tutorial mesh. We must beat or match it everywhere, and the reference's uncertainty counts against us.
- $b$ is a cap that depends neither on OpenFOAM nor on the mesh: 0.01 for the fields, 1 % for the heat release, 0.5 % for the peak $T$, 0.1 mm (half a tutorial cell) for the flame position.
- An entry is INCOMPLETE while $u_q > b/4$ or $u_q > e_q^\mathrm{OF}/2$. It then needs a better reference; neither the cap nor the bar moves. OPEN: which entries the O-022 reference supports.

**4. The baseline is the fastest OpenFOAM we can find.** Among v2606 set-ups whose errors are no larger than those of the tutorial settings on the same mesh (within $u_q$), take the shortest time to
solution. This favours OpenFOAM: it may keep its step error, while we also have to meet the cap $b$. The search must be able to lose us the claim, so it is fixed here, before any timing:
- *Who and how long:* aniruddh's agent runs it on the timing machine, in the order below, all of it. Group 8 holds the five settings orch added (2026-12-28).
- *Procedure:* each group starts from the best set-up of the groups before it. A setting is kept if it is at least 2 % faster (three repeats) and passes the error condition. After the last group, group 1
  is repeated once, because its best values depend on the others. Groups 1 to 4 run on 100x40 and again on the headline mesh, since the pressure solver's ranking changes with size.
- *Freeze:* the winner per size and variant, and every row that lost, go into one run record before the campaign starts.

| Group | Settings tried (tutorial first) |
|---|---|
| 1. time step | `maxCo` 0.4, 0.2, 0.6, 0.8, 1.0 |
| 2. pressure solver | PCG/DIC, GAMG/GaussSeidel, GAMG/DICGaussSeidel, PCG with GAMG as preconditioner; each with relTol 0.1 and 0.01 on the first corrector |
| 3. other linear solvers | PBiCGStab/DILU, smoothSolver/symGaussSeidel; tolerance $10^{-6}$, $10^{-5}$, $10^{-7}$ |
| 4. PIMPLE | 2, 1 and 3 correctors; momentum predictor off, on |
| 5. chemistry, one reaction | `EulerImplicit`; `ode` with `Rosenbrock34`, relTol $10^{-2}$, $10^{-1}$ |
| 5. chemistry, GRI | `seulex`, `Rosenbrock34`, `rodas23`; relTol $10^{-1}$, $10^{-2}$; absTol $10^{-12}$, $10^{-10}$, $10^{-8}$ |
| 6. TDAC, GRI only | off; tutorial (DAC and ISAT at $10^{-4}$); ISAT alone; DAC alone; both tolerances $10^{-3}$; ISAT with 10 times the leaves |
| 7. ranks | 1, 2, 4, 8; `simple` in $x$, in $y$, in both; `scotch` |
| 8. added by orch | `Treact` 500 K, then 700 K if 500 K passes; OpenFOAM built with our solver's flags (`-O3 -march=native`); the mixed-precision (SPDP) build; ISAT alone at $10^{-2}$; `maxCo` 2.0 |

The error condition is always against the tutorial settings, stock build, on the same mesh. It also judges the two faster builds of group 8, so they cannot buy speed with error either.

**Second baseline: DLBFoam** (chemistry load balancing and a faster chemistry solver, for GRI). Its result is quoted next to the first in the headline. OPEN: it is not built yet. If one bounded attempt to build
it against v2606 fails, this section says so with the error, and the headline has one baseline.

**Also reported, never in place of the headline:** the fastest OpenFOAM set-up that meets our own bar. The balanced build of O-022 is allowed there, although stock OpenFOAM does not contain it.

**5. Sizes** are finer meshes of the same flame: 100x40, 200x80, 400x160. Copies of the flame would only repeat the same work. Accuracy is gated at each size that is scored, against the same reference.
- One reaction: headline 400x160. The tutorial mesh takes OpenFOAM 21 s on one core and is too small to say anything about parallel runs.
- GRI: headline 200x80. That is about 8 times the tutorial's 6062 s on one core, so roughly 13 core-hours per run with plain GRI and a third of that with TDAC. If TDAC wins the search, only TDAC is repeated.
- **The headline has both codes on the same mesh.** If our solver meets the bar on a coarser mesh, that equal-accuracy number is reported next to the headline and never replaces it.

**6. Ranks.** Both codes at 1, 2, 4 and 8 ranks on the same machine, each at its best. Strong and weak scaling are measured on one node; larger counts are PROJECTED (ADR-0007 D), including the chemistry's load imbalance and the all-to-alls of our pressure solve.

**7. Repeats.** Five, spread at most 5 %. For runs longer than an hour, three, spread at most 3 %. Always on an idle machine, with address randomisation off and a 60 s pre-burn, as in Phase 1.

**8. Guards against tuning to one flame.**
- *Fixed rules:* time-step rule, tolerances (including the reuse of chemical rates, `keep_rate`) and scheme are the same at every size and in the hold-out.
  The error of `keep_rate` is measured on the scored mesh and in the hold-out, and the scorecard shows the time with and without it. The time-step rule uses only quantities the solver computes (ADR-0011).
- *Hold-out:* both inlet velocities at 0.2 m/s instead of 0.1. Only the inlet velocities, the mesh, the process grid and run or output settings may change. Same bar, with its own reference. One reaction: required. GRI: required on the tutorial mesh.
  Neither code runs the hold-out before the time-step rule, the tolerances and the scheme are frozen. The freeze is a `DECISION:` log line with the commit.
- *Refinement:* on the next finer mesh, our errors must not grow by more than $u_q$.
- *Conservation:* the relative mass error stays below 0.2 % at every step on the scored mesh and is smaller on the next finer one.

## Consequences
- We need a reference for four flames: both variants, each with its hold-out.
- `bench/score.py` is written for the channel. This case gets its own spec file, `bench/eval/counterflow2d.json`, and a scorer that prints CLAIMABLE only if every gate passes. Both come in the PR that turns this draft into a proposal.
- What would make us revisit this: a cluster (then the headline size grows), or a gate that blocks a better design.
