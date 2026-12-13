---
id: A-038
title: Experiment: node-aware x-z rank placement for halo traffic (card node-aware-halo-placement; -85 % network msgs/bytes by count)
status: done
owner: aniruddh
phase: p1d
module: solvers/channel395/src/core
depends: [A-037]
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

Card: kb/techniques/node-aware-halo-placement.md (shortlist A-037 section, rank 1).

**Predicted (counts, a037-comm-counts-v9):** with each node holding a compact x-z block of ranks (6x8 for 48 ranks per node), network-crossing messages per step −85 % and network bytes −85 % at every p. Rank-level synchronisations are unchanged; most become intra-node. Bitwise identical (placement only).

**The one change** (`core/decomp` + process-grid choice):
- Build the px x 1 x pz Cartesian communicator from our own node-aware ordering. `MPI_Comm_split_type(SHARED)` gives the node; tile the rank grid with near-square node blocks. Do not rely on `MPI_Cart_create(reorder=1)`.
- Runtime option `run.node_blocks auto|off`. A virtual node size (`run.node_size N`) so a single desktop can exercise the mapping.
- The node block is derived from ranks per node, never hardcoded (CLAUDE.md rule 10).

**Measurement:**
1. Bitwise compare against the current build, same px x pz (lab-2, 8 ranks).
2. An off-node neighbour count printed at startup for a virtual node size: e.g. 8 ranks as 2 "nodes" of 4, and the 48-rank analytic case in a unit test. Check it against $(2b_x + 2b_z)/(4 b_x b_z)$.
3. Perf on one node: no regression (x16 np 4, d1/lab-4).

**Model (separate protected PR, orch's approval):** bench/model halo traffic with a node-local fraction for 2D node blocks (extend geometry self-test 7). The time gain stays PROJECTED until O-002.

**Adopt** if bitwise identical, the off-node count matches the formula, and there is no single-node regression beyond 1 %. The measured multi-node gain waits for a cluster (O-002).

## Notes log
- 2026-12-13 12:57 UTC aniruddh: created
- 2026-12-13 13:42 UTC aniruddh: claimed
- 2026-12-13 14:04 UTC aniruddh: claimed -> review -- PR #139 (record a038-node-blocks): bitwise on lab-4 (369) and lab-2 (376b/376d, FFT 1x1x8 and 1x2x4, mg real/virtual nodes); default on; test_procgrid 28 vs 98 of 192 off-node at 48/node (ASSUMED)
- 2026-12-13 14:42 UTC orch: review -> done -- orch sign-off: merged (#139/#141 resp. #137), bitwise vs main
