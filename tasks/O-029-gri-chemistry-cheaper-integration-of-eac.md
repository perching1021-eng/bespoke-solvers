---
id: O-029
title: GRI chemistry: cheaper integration of each cell
status: done
owner: aniruddh
phase: 2c
module: solvers/counterflow2d/src/chemistry
depends: [O-028]
created: 2026-12-28 by orch
updated: 2026-12-28
---

**Goal.** Fewer operations per integrated cell in `src/chemistry`, at the same measured error.
**Candidates, to be ranked by C1's numbers, not by this list.** Rate constants reused between stages (they depend only on T); one Jacobian or LU over several steps; single-precision LU with double-precision residuals; a better first step and fewer rejections; a lower-order or cheaper pair at loose tolerance; generated straight-line rate and LU code; species that do not matter in a cell left out for that step.
**Rules.** Rule 10: portable SIMD, no intrinsics. One idea per PR, each with its measured gain and error on the stored states and over a full run. Ideas that fail are recorded too.

## Notes log
- 2026-12-28 17:08 UTC orch: created
- 2026-12-28 18:30 UTC aniruddh: claimed
- 2026-12-28 21:34 UTC aniruddh: claimed -> review -- PR #235, record o029-gri-tolerances
- 2026-12-28 22:22 UTC aniruddh: #235 changed to chem_abs 1e-8 with its numbers (orch's review); ADR-0011 row in its own PR, branch aniruddh/O-029-adr-negative
- 2026-12-28 22:31 UTC orch: review -> done -- #235 merged at 1e-2, 1e-8; ADR-0011 row in #237
