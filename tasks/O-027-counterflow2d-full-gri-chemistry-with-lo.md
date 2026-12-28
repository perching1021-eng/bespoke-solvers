---
id: O-027
title: counterflow2d: full GRI chemistry with load balancing, then timing
status: claimed
owner: aniruddh
phase: p2e
module: solvers/counterflow2d
depends: [O-023, O-024, O-026]
created: 2026-12-28 by orch
updated: 2026-12-28
---

**Goal.** Full GRI chemistry in the flow solver, with load balancing across ranks.
**Done when.** It meets the ADR-0010 bar on the GRI case; imbalance is measured with and without balancing; the scale projection includes chemistry work and the balancing messages. Then the pre-registered timing campaign with orch.

## Notes log
- 2026-12-28 14:17 UTC orch: created
- 2026-12-28 16:31 UTC aniruddh: claimed
