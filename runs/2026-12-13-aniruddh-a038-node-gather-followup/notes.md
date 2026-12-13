# A-038 follow-up: node ids gathered to world rank 0, not all-gathered (orch's review of #139)

Branch `aniruddh/A-038-node-gather` at 0a2713f, compared with main d5b3e50 on d1 (job 384). Release builds with warnings as errors.

- **Why:** `makeDecomp` all-gathered every rank's node id, holding $p$ ints on every rank: 4 MB each at $10^6$ ranks, plus a full all-gather at start-up. The ids feed only the off-node message counts, which are rank 0's log line and metrics. The placement key (`nodeBlockRank`) is computed from local data.
- **Change:** `MPI_Gather` to world rank 0. The counts are computed there; on other ranks they stay 0 (documented in decomp.hpp).
- **Check:** full ctest 100 %. With virtual nodes and multigrid, 12 steps:

| np | node_size | blocks | log line vs main | metrics vs main | restart.bin vs main |
|---|---|---|---|---|---|
| 8 | 4 | true | SAME (8 of 32 off-node, default 16) | same | IDENTICAL |
| 6 | 2 | true | SAME (12 of 24, default 20) | same | IDENTICAL |
| 8 | 4 | false | SAME (16 of 32) | same | IDENTICAL |

Files: `384-d1.log` (redacted), `scripts/`.
