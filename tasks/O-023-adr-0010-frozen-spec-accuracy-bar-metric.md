---
id: O-023
title: ADR-0010 + frozen spec: accuracy bar, metric, baseline and sizes for counterflow2d (protected)
status: claimed
owner: aniruddh
phase: p2b
module: docs/decisions
depends: [O-022]
created: 2026-12-28 by orch
updated: 2026-12-29
---

**Goal.** ADR-0010 plus the frozen spec: what counts as accurate enough and what the speed-up measures, for this case. Protected paths: separate PR, orch approves.
**Must settle.**
- The bar. Starting proposal: our error against the reference is no larger than OpenFOAM's on the tutorial mesh, plus the reference's own uncertainty. This flow is laminar, so ADR-0003's turbulence statistics and eddy-turnover window do not apply.
- What is solved: the 0.5 s transient, or only the final settled flame. This is Aniruddh's decision and is asked. ASSUMPTION until he answers: the transient, over the same simulated time for both codes. If only the settled flame counts, OpenFOAM must be allowed its own fast route to it as well.
- The baseline: stock and tuned OpenFOAM, and tuned includes TDAC for GRI.
- The scoring sizes: the tutorial mesh is only 4,000 cells. Say how larger sizes are made (finer mesh, not copies of the flame, unless justified).
- A hold-out (e.g. another inlet speed), so nothing is tuned to one flame.
**Done when.** Merged before any timing campaign. Timing is pre-registered with orch as in Phase 1.

## Notes log
- 2026-12-28 14:17 UTC orch: created
- 2026-12-28 16:21 UTC aniruddh: claimed
- 2026-12-29 15:49 UTC aniruddh: #226: Aniruddh's decision on OH/CO at 0.1 s in ADR-0010, json, scorer (dfbe73a7)
