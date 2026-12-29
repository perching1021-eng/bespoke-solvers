---
id: O-031
title: counterflow2d: faster flow and pressure steps, less communication
status: done
owner: aniruddh
phase: 2d
module: solvers/counterflow2d/src/flow
depends: [O-022]
created: 2026-12-28 by orch
updated: 2026-12-29
---

**Goal.** Make everything except chemistry fast, once O-022 is done.
**Candidates, to be ranked by measurement on one node and by the projection.** An absolute floor for the pressure tolerance, justified with the metric; fewer CG iterations; multigrid in place of the all-to-alls; halo exchange overlapped with interior work; fewer RKL2 stages or scalars packed for SIMD.
**Context.** With GRI these parts are small today, but they grow in share as the chemistry gets faster (C tasks), and the all-to-alls decide the scaling at large rank counts.

## Notes log
- 2026-12-28 17:08 UTC orch: created
- 2026-12-28 19:28 UTC aniruddh: aniruddh: prototype on branch aniruddh/O-031-scalar-blocks (transport stages for a few species at a time; same results bit for bit on 1 and 4 ranks); timing queued on lab-2. Not opened as a PR: O-028's record and O-029 come first.
- 2026-12-28 21:34 UTC aniruddh: claimed
- 2026-12-28 22:26 UTC aniruddh: claimed -> review -- PRs #238, #239, #240 (stacked)
- 2026-12-29 07:27 UTC orch: review -> done -- #238, #239, #240 merged; record o031-transport
