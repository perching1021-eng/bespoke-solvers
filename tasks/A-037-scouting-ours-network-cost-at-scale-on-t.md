---
id: A-037
title: Scouting: ours' network cost at scale on the v7 mesh (multigrid halos: bandwidth 1e3-1e5, latency >= 3e5)
status: done
owner: aniruddh
phase: 1b
module: kb
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-14
---

Scouting slice (Aniruddh, 2026-12-13: "start scouting on the communication bottleneck"). One bottleneck: ours' NETWORK cost at the target
scale on scorecard v7's mesh (40x50x48 boxes), from projection v9 (o017-layout-projection-v9, o017-v9-absolute; PROJECTED, network ASSUMED).

The number being attacked (results/scout-comm/breakdown.py on the registered v9):
- weak, every p: network 52.5 of 140-142 ms per step (37 %). Bandwidth 46.5 ms = multigrid halos 34.5 (25 % of the step) + momentum
  halos 12.0 (9 %); latency 5.9-8.2 ms, mostly multigrid halo messages (2112-2688 per step, 4.8-6.1 ms).
- strong: bandwidth-bound at 3e4-1e5 (bandwidth 43-52 % of the step, ~74 % of it multigrid); latency-bound at >= 3e5 (7.3 of 10.8 ms at
  1e6; multigrid halo messages 4.8 ms = 44 % of the step, collectives 1.7 ms).
- Model check against mpicount on the v9 calibration blocks (job 354, 2x1x2): model bytes 5-16 % ABOVE measured, messages 11-52 % above:
  the bottleneck is real and the model is slightly conservative (results/scout-comm/audit.py).

Deliverables: kb cards (new or extended) for each lever, a new shortlist section ranked by G (Amdahl at the v9 target fractions), C, E, R;
experiment tasks for the top items (each with its one change, measurement, accuracy check and adopt/reject rule). No speedup claimed.

## Notes log
- 2026-12-13 12:35 UTC aniruddh: created
- 2026-12-13 12:35 UTC aniruddh: claimed
- 2026-12-13 12:58 UTC aniruddh: Slice done: PR #130 (8 cards + shortlist section), record a037-comm-counts-v9, experiments A-038 (node-aware), A-039 (CA smoothing), A-040 (warm start). Searched: node-aware/Nodecart, CA deep ghosts (miniGMG, Singh, Basu), mixed-precision halos, Le&Moin pressure-once, overlap, coarse redistribution (BoxMG, PETSc, HPGMG), hybrid MPI+OpenMP, neighbourhood/persistent collectives (Comb), async MG (parked). Future v*proj scripts: assert equal weak boxes per rank (orch #126 item 2).
- 2026-12-13 13:01 UTC aniruddh: claimed -> review -- PR #130 (kb, docs-only, auto-merge after CI); record a037-comm-counts-v9; tasks A-038/039/040
- 2026-12-14 05:09 UTC orch: review -> done -- orch sign-off sweep 14 Dec: all PRs merged; outcome recorded
