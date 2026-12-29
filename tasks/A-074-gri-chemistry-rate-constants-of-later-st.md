---
id: A-074
title: GRI chemistry: rate constants of later stages from the first stage
status: done
owner: aniruddh
phase: 2c
module: solvers/counterflow2d/src/chemistry
depends: [O-028]
created: 2026-12-28 by aniruddh
updated: 2026-12-29
---

**Goal.** Make one integration step of the GRI kernel cheaper without changing the numerics.
**Why.** Record `o028-chemistry-profile`: 36.5 % of the kernel is rate constants and thermodynamics, computed from scratch in each of the four stages, although T hardly moves between the stages of one step.
**Do.** In stages 2 to 4, get every rate constant from its value in stage 1: ln k(T) - ln k(T0) = beta ln(T/T0) - Ta (1/T - 1/T0) is exact and small, so a short polynomial replaces the full exponential. The same for the equilibrium constants. A cell whose T moved too far uses the full exponential; the choice is made per cell, so no result depends on which cells are advanced together.
**Bound.** 1.2 on the kernel (three quarters of 36.5 %, about 60 % of which goes away). ISA-independent: it saves flops, not memory traffic.
**Check.** Kernel time on stored states of our own solver (exclusive slot), error per species unchanged, full 0.5 s runs on 100x40 and 200x80 without kept rates equal to the ones before to well below the tolerance.
**Adopted if** the kernel gets at least 10 % faster and no gated field moves by more than 1e-6 without kept rates.

## Notes log
- 2026-12-28 22:33 UTC aniruddh: created
- 2026-12-28 22:33 UTC aniruddh: claimed
- 2026-12-29 07:11 UTC aniruddh: Changed after measuring: of the 36 %, 38 % is the sum of ln Kc and 42 % the exponentials. 1/Kc from per-species factors replaces both for the 309 reversible reactions. Branch aniruddh/A-074-stage-constants; full 0.5 s runs equal to round-off without kept rates (1.9e-10 gated, 4e-7 any species). Job 656 on lab-2 times it.
- 2026-12-29 08:55 UTC aniruddh: claimed -> review -- PR #242
- 2026-12-29 09:05 UTC orch: review -> done -- #242 merged, record a074-kc-factors
