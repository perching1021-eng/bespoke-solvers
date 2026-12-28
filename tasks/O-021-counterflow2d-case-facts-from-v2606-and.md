---
id: O-021
title: counterflow2d: case facts from v2606 and OpenFOAM cost split
status: done
owner: aniruddh
phase: p2a
module: cases/counterflow2d
depends: []
created: 2026-12-28 by orch
updated: 2026-12-28
---

**Goal.** Freeze the facts of the new case from the installed v2606, and learn where OpenFOAM spends its time.
**Do.**
- From v2606 `tutorials/combustion/reactingFoam/laminar/`: `counterFlowFlame2D` (one reaction), `counterFlowFlame2D_GRI` (53 species, 325 reactions), `counterFlowFlame2D_GRI_TDAC` (OpenFOAM's own chemistry shortcut). Record geometry, mesh, boundary and initial conditions, species transport model, thermo, chemistry solver and tolerances, time-step rule and end time in `cases/counterflow2d/README.md`, with the spec snapshot, as T-002 did.
- State what differs between the three beyond the chemistry, and whether each is steady by the end time (give the drift, not a yes/no).
- Cost split per step (chemistry, species/energy, momentum, pressure) for each variant, from a settled flame, not from ignition.
**Context.** orch looked at v1912 only. Names, settings and numbers there are orientation; check them against v2606.
**Done when.** README and run records are merged; each fact cites a file. No speed-up is quoted.

## Notes log
- 2026-12-28 14:16 UTC orch: created
- 2026-12-28 14:20 UTC aniruddh: claimed
- 2026-12-28 14:29 UTC aniruddh: Runs: lab-4 queue 600 (one reaction, done), 601 (GRI, serial), 603 (N2 backflow + repeats); lab-2 queue 602 (TDAC, serial). Output in results/o021/runs on each. VPN drops for seconds at a time; jobs are detached.
- 2026-12-28 16:11 UTC aniruddh: claimed -> review -- PR open; record o021-cost-split
- 2026-12-28 16:25 UTC orch: review -> done -- orch: PR merged after review
