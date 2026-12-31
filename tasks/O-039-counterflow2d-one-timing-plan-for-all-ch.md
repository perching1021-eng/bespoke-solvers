---
id: O-039
title: counterflow2d: one timing plan for all changes that wait for the scorecards
status: done
owner: apratim
phase: p2e
module: bench
depends: []
created: 2026-12-31 by orch
updated: 2026-12-31
---

**Goal.** After the scorecards several finished changes want a clean timing on host6: #267, #276, the absolute stop with two all-reduces (`v2`), and the four chemistry builds of O-038. One short plan for all of them, so that host6 is needed once.
**Do.**
1. One branch per step of the stack, each on top of the one before: 08a2fbcc, #267, #276, `v2`, `v2` with the chemistry of O-038. Rebase where needed; results as in the records (bit for bit where they were, else the known changes).
2. Half a page: builds, meshes, ranks 1, 2, 4, 8, order (versions in turn), repeats, and what decides, fixed before any time is seen:
   - #267, #276 and `v2`: merged if no rank count from 1 to 8 gets slower by more than the spread. Their gain lies at larger counts.
   - wider batch: at least 5 % off the whole run; 32 bits: its better build at least 5 % off the better one in 64 bits (GRI, 200x80, 4 ranks).
3. Expected length on host6.
**Rules.** Nothing runs on host6 before orch says so. `main` stays frozen at 08a2fbcc until the scorecards; the claim is made with the frozen solver.
**Done when.** The branches are pushed and the page is reviewed by orch.

## Notes log
- 2026-12-31 19:48 UTC orch: created
- 2026-12-31 20:02 UTC apratim: claimed
- 2026-12-31 20:10 UTC apratim: claimed -> review -- Record o039-timing-plan; branch apratim/O-039-v2-chem32 (2c3b3c64) on v2. About 8.3 h.
- 2026-12-31 22:51 UTC orch: review -> done -- orch: plan approved (record o039-timing-plan); runs after the scorecards and after the test of the slow rank, by aniruddh
