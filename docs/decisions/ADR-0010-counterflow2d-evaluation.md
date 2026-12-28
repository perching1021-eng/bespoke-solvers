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
- $b$ is a cap that does not depend on OpenFOAM: 0.02 for the fields, 2 % for the heat release, 1 % for the peak $T$, 0.2 mm (one tutorial cell) for the flame position. OPEN: confirm that the reference supports it, $u_q \le b/4$.
- If $u_q > e_q^\mathrm{OF}/2$ for some quantity and time, that entry is INCOMPLETE. It needs a better reference, not a wider bar.

**4. The baseline is the fastest OpenFOAM we can find.** Among v2606 set-ups whose errors are no larger than those of the tutorial settings on the same mesh (within $u_q$), take the shortest time to solution. The search covers:
linear solvers and their tolerances; the time step; the chemistry solver and its tolerances; TDAC for GRI; and the number of ranks and the decomposition. The search is recorded, and its winner is frozen before the timing campaign.
- The headline compares us with that baseline. This favours OpenFOAM: it may keep its step error, while we also have to meet the cap $b$.
- Reported next to it: the fastest OpenFOAM set-up that meets our own bar, if one is affordable. That is the comparison at equal accuracy.

**5. Sizes** are finer meshes of the same flame: 100x40, 200x80, 400x160. Copies of the flame would only repeat the same work. Accuracy is gated at each size that is scored, against the same reference.
- One reaction: headline 400x160. The tutorial mesh takes OpenFOAM 21 s on one core and is too small to say anything about parallel runs.
- GRI: headline 200x80. OPEN: affordable? About 8 times the tutorial's 6062 s on one core, so roughly 13 core-hours per run with plain GRI and a third of that with TDAC.
- Our solver may use a coarser mesh than the size it is compared with, if it meets the bar there. Then both numbers are quoted: on the same mesh, and at the same accuracy.

**6. Ranks.** Both codes at 1, 2, 4 and 8 ranks on the same machine, each at its best. Strong and weak scaling are measured on one node; larger counts are PROJECTED (ADR-0007 D), including the chemistry's load imbalance and the all-to-alls of our pressure solve.

**7. Repeats.** Five, spread at most 5 %. For runs longer than an hour, three, spread at most 3 %.

**8. Guards against tuning to one flame.**
- *Fixed rules:* time-step rule, tolerances and scheme are the same at every size and in the hold-out. The time-step rule uses only quantities the solver computes (ADR-0011).
- *Hold-out:* both inlet velocities at 0.2 m/s instead of 0.1. Only the inlet velocities, the mesh, the process grid and run or output settings may change. Same bar, with its own reference. One reaction: required. GRI: required on the tutorial mesh.
- *Refinement:* on the next finer mesh, our errors must not grow by more than $u_q$.
- *Conservation:* the relative mass error stays below 0.5 % at every step on the scored mesh.

## Consequences
- We need a reference for four flames: both variants, each with its hold-out.
- `bench/score.py` is written for the channel. This case gets its own spec file, `bench/eval/counterflow2d.json`, and a scorer that prints CLAIMABLE only if every gate passes. Both come in the PR that turns this draft into a proposal.
- What would make us revisit this: a cluster (then the headline size grows), or a gate that blocks a better design.

## Questions for orch
1. Is the cap $b$ acceptable, or do you want it tied to the mesh?
2. Is a hold-out at twice the inlet velocity far enough from the scored flame?
3. Is three repeats enough for runs longer than an hour?
