---
id: T-018
title: Performance: bespoke v0 vs OpenFOAM on the laptops
status: done
owner: aniruddh
phase: 1e
module: bench
depends: [T-017, T-005]
created: 2026-12-11 by bootstrap
updated: 2026-12-12
---

## Goal
Measure the speedup honestly: cost to reach the same simulated time at matched accuracy, plus strong and weak scaling 1-8 ranks.

## Context / pointers
- Metrics and rules: docs/performance-methodology.md and ADR-0005.

## Definition of done
- [ ] docs/reports/v0-performance.md
- [ ] all numbers traceable to run records

## Notes log
- 2026-12-11 bootstrap: created
- 2026-12-11 14:02 UTC orch: Salvage: previous M5 (5-11x per step, best of 2 repeats, one laptop). Needs ADR-0007 gates: >=5 repeats, both laptops, headline size x16.
- 2026-12-11 20:00 UTC aniruddh: claimed
- 2026-12-11 20:01 UTC aniruddh: Plan (aniruddh): (1) run_baseline.sh SIZE=stock|x4|x16: blockMesh vertices and cells scaled in x,z; 0/ internal fields tiled a x b in blockMesh order (tile_fields.py; boundary values are uniform, so only internalField). (2) Ours: scorecard mesh 40x50x60 per box (x16 = 160x50x240, Lx 16, Lz 8), time.cfl 1.0, FFTW measure + wisdom. Manifest dt.ours = mean dt of the accuracy run t017-z2-cfl10 (laminar-start perf runs would give an unrepresentative adaptive dt; cost per step does not depend on the flow for our direct solver). OF from the tiled turbulent field (GAMG iterations depend on the flow). (3) One recipe script with machine-specific pinning in env, so the partner's laptop can run it (ESCALATE logged: second machine). np 1,2,4, 5 repeats, --mpicount + injected-latency records.
- 2026-12-11 20:21 UTC aniruddh: Full perf series running on aniruddh-laptop (idle, night): results/t018-full.sh, PID 942068, log results/t018-full.log; tree results/wt-t018 = main + PR #18 + PR #20 (merge: trivial comment-table conflict in main.cpp) + T-018 working files. x16 OF tiling verified: 960k cells, 1.31M shifted cell pairs identical after renumberMesh, wall-bounded profile. Smoke test OK. Records not pushed until spreads are checked.
- 2026-12-11 20:22 UTC aniruddh: claimed -> review -- PR #23 (recipe; code). Report PR follows after the laptop series.
- 2026-12-11 21:16 UTC aniruddh: Laptop series done: records perf-{ours,of}-{stock,x4,x16}-aniruddh-laptop. Report PR #25 (docs, auto-merge): per-code tables, no speedup (scorecard NOT CLAIMABLE: spec min window unset; ours x4 np1 spread 5.1 % after 3 attempts, medians agree < 1 %; 1 machine). Recipe PR #23 (+ run_scaling OF dt fix, more steps). Manifest: results/eval/scorecard-v0/manifest.json.
- 2026-12-12 02:04 UTC aniruddh: 02:15 UTC: quiet re-run of the ours perf series (OURS_ONLY=1 RECORD=1 bench/perf_channel395.sh aniruddh-laptop) deferred: load 1.68, the human is using the machine. T-008 shows the 5.1% spread at x4 np1 was most likely contention (10-repeat re-measure: 2.0%).
- 2026-12-12 02:06 UTC orch: review -> done -- orch review 2026-12-12: approved (see message 'All pending reviews done')
