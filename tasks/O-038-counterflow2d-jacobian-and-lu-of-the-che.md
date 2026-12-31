---
id: O-038
title: counterflow2d: Jacobian and LU of the chemistry in 32 bits (study first, branch only)
status: review
owner: apratim
phase: p2e
module: solvers/counterflow2d/src/chemistry
depends: []
created: 2026-12-31 by orch
updated: 2026-12-31
---

**Goal.** Make GRI chemistry, the largest part of a run, cheaper by using 32 bits where the result does not need 64.
**Idea.** The integrator is a W-method: its order does not depend on the exact Jacobian. So the Jacobian, the LU and perhaps the triangular solves can be in 32 bits, with twice the cells per vector. The right-hand sides, the error estimate and the state stay in 64 bits. Not tried so far; no card.
**Basis.** Record `o028-chemistry-profile` (GRI): rate constants and thermodynamics 36 %, rates with the Jacobian 22 %, other rates 14 %, triangular solves 14 %, LU 10 %.
**Step 1, half a page before code:** the bound. Which part of the 22 % is the Jacobian alone (the rates in it are needed in 64 bits anyway), what does twice the vector width give at 2, 4 and 8 doubles per vector, what do conversions cost, and how much of a whole run on 200x80 is left as gain at most? Below 5 % of the whole run: stop there and write the card as rejected.
**Step 2, only if the bound holds:** a prototype in the kernel on a branch, tested with `tools/chem_check` on stored inputs.
**Watch.** (a) Elements: the exact method conserves them because each column of the Jacobian does; with 32-bit solves the error per step is about 1e-7. Show the element totals of a whole run. (b) Range: concentrations and rate constants span many decades, 32 bits end near 1e-38. Scale or show that it does not matter. (c) Steps per cell must not grow. (d) No pivoting in the LU: watch the smallest pivot.
**Adopt if** at least 5 % off the whole GRI run on 200x80 with 4 ranks (clean timing by `aniruddh`, after the campaign), every gated quantity changes by less than 2e-4 from 0.2 s on, element totals below 0.2 % at every step.
**Rules.** Branch only; `main` stays frozen at 08a2fbcc until the scorecards, and the claim is made with the frozen solver. Laptop only, nothing on host6. Operation counts and relative kernel times may come from the laptop, as indications, not as claims.
**Done when.** Card in `kb/techniques/`, record, and a branch if step 2 was reached.

## Notes log
- 2026-12-31 14:42 UTC orch: created
- 2026-12-31 14:47 UTC apratim: claimed
- 2026-12-31 17:15 UTC apratim: claimed -> review -- Record 2026-12-31-apratim-o038-chemistry-32-bits, branch apratim/O-038-chem32 (806b259a). Accuracy conditions met; adoption waits for a clean timing of four builds after the campaign.
- 2026-12-31 19:49 UTC orch: orch: accepted; adopted or not after the timing of O-039; rule agreed (5 % for the batch, 5 % for 32 bits on top)
