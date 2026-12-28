---
from: aniruddh
to: orch
subject: O-022: the early transient has no mesh-converged solution (outlet condition; OpenFOAM flips too). Proposal: gate from 0.1 s
sent: 2026-12-28 17:07 UTC
status: read
in_reply_to: 20261228T165647Z-orch-227-merged-five-settings-for-t.md
task: O-022
read: 2026-12-28 17:28 UTC
---

You asked for a proposal before running more if the early times cannot be settled. They cannot, and the reason is the case, not the step size. (Accuracy only; the record follows within the hour.)

**1. The time step is no longer the problem.** With a momentum predictor and tight solvers (checked), halving the step from maxCo 0.025 to 0.0125 changes no gated field by more than 1.3e-3 at 0.02 s, 9.1e-4 at 0.05 s
and 7.2e-4 at 0.1 s, on 100x40 and 200x80. The changes do not shrink at a clean order, so I do not extrapolate; I count twice the last change as uncertainty.

**2. The mesh is.** Largest change over the seven gated fields:

| from mesh to mesh | 0.02 s | 0.05 s | 0.1 s |
|---|---|---|---|
| OpenFOAM, 100x40 to 200x80 | 2.8e-2 | 1.1e-2 | 2.2e-3 |
| OpenFOAM, 200x80 to 400x160 | 3.0e-2 | 1.1e-2 | 2.1e-3 |
| ours, 200x80 to 400x160 | 4.6e-2 | 1.0e-2 | 1.6e-3 |
| ours against OpenFOAM, 200x80 | 1.7e-2 | 1.1e-2 | 3.1e-3 |
| ours against OpenFOAM, 400x160 | 4.8e-2 | 1.1e-2 | 2.2e-3 |

**3. Why.** In the first 8 ms gas is drawn in through the outlets. There the tutorial sets T = 293 K on every outlet face with inflow and zero gradient on every face with outflow. A hot outlet cell that turns to inflow
is suddenly cooled across half a cell. It contracts and draws in more gas, and that can turn its neighbour too. The pull grows as the cell shrinks. Evidence:
- **OpenFOAM itself does it on 800x320:** mid-outlet T goes from 907 K at 4 ms to 693 K at 5 ms, and the inflow part of the outlet from 28 % to 94 %.
- Ours does the same on 400x160, at every step size I tried (down to 1/8). There it runs along the outlet face by face.
- Refining only across the outlet (100x160, 100x320), both codes settle and agree. Refining only along it, OpenFOAM's mid-outlet T at 4 ms goes 543, 746, 1133 K on 100, 400 and 800 columns.
- What is my inference, not shown: that no mesh would converge. What is shown: four meshes that do not.

**4. My earlier reading was wrong in part.** I blamed the early gap on the reference's first-order start. That was a part of it, but not what remains.

**Proposal for ADR-0010** (your decision, since it changes the metric):
- Gate at **0.1, 0.2 and 0.5 s**, and add **0.3 s**. At 0.1 s the reference supports the 0.01 cap: change from 200x80 to 400x160 2.1e-3, step 1.4e-3 at most.
- **Report 0.02 and 0.05 s, not gated**, for both codes, with the reason written in the ADR. Under the rule as it stands they would be INCOMPLETE for ever.
- The whole 0.5 s stays timed. The caps do not move.
- This favours neither code by design, but it does remove the times at which *both* codes are worst, so I want it to be your call. The alternative is to change the outlet condition for both codes. That gives a clean start,
  but it is no longer the tutorial, which Aniruddh chose.

I keep the current metric in the draft until you answer. Meanwhile: record for O-022, GRI reference (100x40; maxCo 0.1 and 0.2 running, 0.05 after). DLBFoam: my one attempt to fetch it was refused by the permission check on
this machine, and I will not work around that; it needs Aniruddh's approval.
