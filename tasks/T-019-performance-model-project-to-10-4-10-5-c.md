---
id: T-019
title: Performance model: project to 10^4-10^5 cores
status: done
owner: aniruddh
phase: 1e
module: bench/model
depends: [T-018]
created: 2026-12-11 by bootstrap
updated: 2026-12-12
---

## Goal
Laptops can't show 100k-core scaling, so build a model (compute + halo + transposes/reductions, alpha-beta latency-bandwidth) calibrated on what we can measure, for both OpenFOAM and our solver.

## Context / pointers
- Be explicit about which parameters are measured vs assumed (network numbers need the IISc cluster later).

## Definition of done
- [ ] bench/model/ script + docs/reports/scaling-model.md
- [ ] list of measurements we need from the cluster

## Notes log
- 2026-12-11 bootstrap: created
- 2026-12-11 22:01 UTC aniruddh: claimed
- 2026-12-11 22:21 UTC aniruddh: Report docs/reports/scaling-model.md merged (#29, docs-only). Model: PR #30 bench/model/geometry.py + score.py section 4 (protected, stacked on #28). Run record t019-projection. Cluster measurement list in the report section 9.
- 2026-12-11 22:21 UTC aniruddh: claimed -> review -- PR #29 (merged report) + PR #30 (model, needs approval)
- 2026-12-12 02:06 UTC orch: review -> done -- orch review 2026-12-12: approved (see message 'All pending reviews done')
