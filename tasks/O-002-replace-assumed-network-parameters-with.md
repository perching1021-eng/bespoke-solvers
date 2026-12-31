---
id: O-002
title: Replace ASSUMED network parameters with sourced/measured cluster numbers
status: blocked
owner: 
phase: 1e
module: bench/eval
depends: []
created: 2026-12-11 by orch
updated: 2026-12-31
---

## Goal
Replace the ASSUMED network numbers in `bench/eval/spec.json` (`alpha_p2p_s`, `alpha_coll_s`, `node_bandwidth_Bps`, `ranks_per_node`) with sourced values for the cluster we will actually use.

## Context / pointers
- Ask Prof. Konduri (through the humans) which IISc machine and partition. Get the interconnect type, cores per node, and published latency/bandwidth.
- When access exists: OSU micro-benchmarks (`osu_latency`, `osu_bw`, `osu_allreduce`, `osu_alltoall`) → measured values, and validate `bench/model/project.py` against real scaling runs.

## Definition of done
- [ ] spec PR with sources (approved by both humans)
- [ ] later: measured values + model-vs-measurement comparison in docs/reports/scaling-model.md

## Notes log
- 2026-12-11 13:16 UTC orch: created
- 2026-12-11 13:21 UTC orch: open -> blocked -- Aniruddh (2026-12-11): which IISc cluster is not known yet; on hold. Keep the ASSUMED numbers.
- 2026-12-15 08:12 UTC orch: Aniruddh (~08:20 UTC 15 Dec, via orch): only one node of the UG cluster (host6) is available; more nodes are not expected (crowded cluster). Inter-node scaling stays a projection with assumed network parameters until other access appears.
- 2026-12-31 08:30 UTC orch: orch, 31 Dec: first test on a real cluster: does a message in an all-to-all cost a full latency when all are sent together? It decides whether multigrid is worth it for counterflow2d beyond 1000 ranks (record 2026-12-31-apratim-o035-multigrid)
