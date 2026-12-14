---
id: A-064
title: Bug-fix batch D (external re-audit): model D1 weak tiling legal q, D2 mg_structure coarsest ghosts, D3 pressure.structure in spec [protected]; re-run v11 as v11.1
status: done
owner: aniruddh
phase: p1b
module: bench/model
depends: []
created: 2026-12-14 by aniruddh
updated: 2026-12-14
---

Source: orch msg 20261214T112348Z (HUMAN DECISION, Aniruddh ~11:20 UTC 14 Dec). Verify each claim first (failing test, repro, or file:line reading); REJECTED: with evidence if false. Regression test per fix where feasible.

## Notes log
- 2026-12-14 11:25 UTC aniruddh: created
- 2026-12-14 11:26 UTC aniruddh: claimed
- 2026-12-14 12:34 UTC aniruddh: claimed -> review -- PR #193 (D1+D2), record o017-layout-projection-v11-1; D3 awaiting orch ruling (recommend fold into v11b)
- 2026-12-14 12:59 UTC aniruddh: #193 merged by orch (5cc934b2). D3 per orch option (a): README pointer, protected docs PR #195 (no spec change).
- 2026-12-14 13:36 UTC orch: review -> done -- orch: merged and reviewed (bug-fix round 14 Dec)
