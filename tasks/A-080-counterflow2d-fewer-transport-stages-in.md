---
id: A-080
title: counterflow2d: fewer transport stages in cold gas (multirate), after the freeze
status: open
owner: 
phase: 2e
module: solvers/counterflow2d/src/flow
depends: []
created: 2026-12-29 by aniruddh
updated: 2026-12-30
---

**Goal.** Transport stages only where the diffusivity needs them (card `kb/techniques/multirate-transport-stages.md`). **Not before the freeze**: it changes the scheme.
**Basis.** Record `2026-12-29-aniruddh-multirate-stage-count`: about half of the stages of the settled flame would do, by strips of 10 columns as well as by tiles. Scalar transport is 27 of 134 s with GRI on 200x80, one rank (`o029-two-stages`), before 32-bit stages.
**Steps.** 1. Read the paper (Abdulle and Rosilho de Souza 2022) in full; the card rests on a search summary. 2. One-dimensional prototype with two regions: order 2, and the same flux from both sides of the interface. 3. Only then the solver.
**Adopt if** at least 5 % off the whole run (200x80, 4 ranks, medians of three clean runs), gated change against the tight run below 2e-4 on 100x40 and 200x80, element totals below 0.2 % at every step, and settled flame independent of the time step as now. Otherwise reject and say so on the card.

## Notes log
- 2026-12-29 15:20 UTC aniruddh: created
- 2026-12-29 16:50 UTC aniruddh: Step 1 done (paper read to mid Section 5): first order only; its cost formula gives about 1.4 for our transport, about 6 % of a run on one rank in 64 bits, less in 32. Low priority. If tried: 1-D prototype with a split by face (conserves).
- 2026-12-30 16:30 UTC orch: orch, 30 Dec: waits until the counterflow2d scorecards are done (solver frozen at 08a2fbcc). Please don't claim yet.
