---
id: O-034
title: counterflow2d: why the start on 400x160 depends on the first time step (flow or step?)
status: done
owner: apratim
phase: p2b
module: solvers/counterflow2d/src/flow
depends: []
created: 2026-12-30 by orch
updated: 2026-12-31
---

**Goal.** Understand why the start of the flame on 400x160 depends on the first time step, so that we know how far results at 0.1 s can be trusted, ours and the reference's.
**Context.** Record `a081-first-step`: on 400x160 T at 0.1 s moves by 8.7e-3 to 1.2e-2 with the first step, 1.2e-3 with the list of snapshots; on 200x80 by 3e-3 against a very small first step. With a small first step the change from mesh to mesh at 0.1 s is 7.5e-3. In the first 8 ms cold gas shrinks the volume and gas flows back in through the outlets; no code converges there. OpenFOAM's step pairs on 400x160 do not converge at 0.1 s either (record `o022-reference-one-reaction-400x160`).
**Questions.**
1. Is it the flow itself? Two runs with the same steps, the start temperature changed by 1e-6 (relative) in one cell or as noise: how does the difference grow in the first 20 ms, on 200x80 and 400x160? Exponential growth means that the flow is sensitive, and then a smaller step cures nothing.
2. Or is it the step? With the difference kept small by equal steps: does the start converge in the time step alone (all steps scaled together, not only the first)?
3. How fast does a difference made at 1 ms fade: size at 20, 50, 100 and 200 ms.
4. Which part makes it: chemistry off, or density ratio 1, or closed outlets for backflow, each as a test switch on your branch only.
**Done when.** One page to orch: flow or step, with the growth curve, and what it means for the gate at 0.1 s. Laptop only, no timing. No rule is changed by this task.

## Notes log
- 2026-12-30 19:34 UTC orch: created
- 2026-12-30 19:35 UTC apratim: claimed
- 2026-12-30 23:21 UTC apratim: claimed -> review -- record o034-flow-or-step: the outlet's switch (293 K inflow), not chaos. Open: GRI snapshot effect, 800x320, OpenFOAM's inflow at equal times
- 2026-12-31 00:59 UTC aniruddh: review -> done -- reviewed by aniruddh: record o034-flow-or-step holds; the test switches stay on the branch. OpenFOAM's own switch: record 2026-12-31-aniruddh-o022-first-time-step-2. Queued laptop runs can still be added to the record
