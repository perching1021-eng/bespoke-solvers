---
id: O-027
title: counterflow2d: full GRI chemistry with load balancing, then timing
status: claimed
owner: aniruddh
phase: p2e
module: solvers/counterflow2d
depends: [O-023, O-024, O-026]
created: 2026-12-28 by orch
updated: 2026-12-31
---

**Goal.** Full GRI chemistry in the flow solver, with load balancing across ranks.
**Done when.** It meets the ADR-0010 bar on the GRI case; imbalance is measured with and without balancing; the scale projection includes chemistry work and the balancing messages. Then the pre-registered timing campaign with orch.

## Notes log
- 2026-12-28 14:17 UTC orch: created
- 2026-12-28 16:31 UTC aniruddh: claimed
- 2026-12-28 16:44 UTC aniruddh: PR #227 (GRI, sharing, rate reuse); record o027-gri-100x40; 200x80 GRI run going on host6 (results/o027/gb2-200x80)
- 2026-12-29 16:01 UTC aniruddh: PR #251: filter for disturbed/throttled runs in the timing harness; host6 package 0 overheats, asked for package 1
- 2026-12-30 11:20 UTC aniruddh: Campaign kit ready on host6 (results/timekit; copy in results/ops/timekit on aniruddh's laptop): plans.py (gated points), after.py (light tuning, plain GRI), cool.sh, hot.sh, go.sh. Rehearsed for 0.002 s with all variants on 11:12 UTC 30 Dec; go.sh refuses to start until a BINDING file exists. Waiting for orch: cool-down limit on host6, Treact with TDAC.
- 2026-12-31 03:47 UTC aniruddh: timing of GRI started 2026-12-31 03:35:16 UTC on host6 (time/gri, go.sh); plan and harness cf4ff50c
