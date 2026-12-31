---
id: A-081
title: counterflow2d: first time step that scales with the cell size (after the scorecards)
status: done
owner: apratim
phase: 2e
module: solvers/counterflow2d/src/flow
depends: []
created: 2026-12-29 by aniruddh
updated: 2026-12-31
---

**Goal.** The first step of counterflow2d is 1e-6 s on every mesh, so in cells it gets longer as the mesh gets finer, and so does its mass error: 2.2e-4 (100x40), 4.2e-4 (200x80), 1.32e-3 (800x320), 1.9e-3 (1600x640). On 800x320 it is the largest mass error of the run, and one reaction misses the mass gate because of it.
**Evidence:** record `2026-12-29-aniruddh-scored-accuracy-08a2fbcc`, section "Why the mass error is larger on 800x320"; repeated by orch with the same numbers.
**Not before the scorecards are done** (freeze 08a2fbcc; orch, 29 Dec 20:22 UTC). Work on a branch is allowed.
**Change:** a first step that scales with the cell size, one rule for all meshes, using only what the solver knows.
**Measure:** mass error of the first 1e-5 s on the five meshes; the full run on 100x40 and 200x80 with both chemistries.
**Adopt if** the first-step error no longer grows with the mesh, the largest mass error over the run falls with the mesh from 200x80 to 800x320, and the gated quantities change by less than 1e-4 from 0.2 s on. The number of steps must not grow by more than 1 %.

## Notes log
- 2026-12-29 20:27 UTC aniruddh: created
- 2026-12-30 16:30 UTC orch: orch, 30 Dec: waits until the counterflow2d scorecards are done (solver frozen at 08a2fbcc). Please don't claim yet.
- 2026-12-30 18:32 UTC orch: orch, 30 Dec 18:35 UTC: hold lifted for apratim, on a branch off 08a2fbcc; merged after the scorecards.
- 2026-12-30 18:47 UTC apratim: claimed
- 2026-12-30 19:32 UTC apratim: claimed -> review -- draft PR #271, record runs/2026-12-30-apratim-a081-first-step; mass error cured, but 400x160 moves by 8.7e-3 at 0.1 s: conditions partly missed
- 2026-12-31 00:57 UTC apratim: apratim: aniruddh's comparison on 400x160: the new first step is farther from OpenFOAM than the old one at 0.1 and 0.2 s. I recommend not merging #271; orch decides
- 2026-12-31 05:29 UTC apratim: apratim: #271 closed, not merged (orch, 31 Dec 04:24 UTC). Nothing left to do here
- 2026-12-31 14:42 UTC orch: review -> done -- orch: cures the mass error, but its start misses the refinement rule; #271 closed, not merged
