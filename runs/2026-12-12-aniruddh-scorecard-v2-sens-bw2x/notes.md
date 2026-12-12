# Run: scorecard-v2-sens-bw2x (network-bandwidth sensitivity of scorecard v2's projection; O-014 / T-020)

**Question:** How much of scorecard v2's projected deficit at scale (ours 0.31–0.77× strong, 0.45–0.70× weak) comes from the ASSUMED
network bandwidth of 12.5 GB/s per node? (orch, 2026-12-12 12:11 UTC)

**Setup:** `bench/score.py` (main 647a824) on the scorecard v2 manifest (`manifest.json`, identical to `scorecard-v2-o014`'s) with a
**scratch copy of the spec** (`spec-bw2x.json`): only `network.node_bandwidth_Bps` doubled to 25 GB/s and its `_source` label
changed. Every other parameter is unchanged (2 µs p2p, 3 µs collective, 48 ranks per node). Not a spec change: `bench/eval/spec.json` is untouched.

**Result** (`card-bw2x.txt` §4, PROJECTED, network still ASSUMED). Cost ratio, pimpleFoam ÷ ours, per unit simulated time:

| | $10^3$ | $10^4$ | $10^5$ ranks |
|---|---|---|---|
| strong, 12.5 GB/s (scorecard v2) | 0.77× | 0.44× | 0.31× |
| strong, 25 GB/s | 0.97× | 0.59× | 0.40× |
| weak, 12.5 GB/s (scorecard v2) | 0.70× | 0.59× | 0.45× |
| weak, 25 GB/s | 0.90× | 0.79× | 0.63× |

With twice the bandwidth ours becomes compute-bound up to $10^4$ (strong) and $10^4$ (weak), but stays bandwidth-bound at $10^5$. The
measured verdict is unchanged (it does not depend on the network).

**Conclusion:** the deficit is not an artefact of the bandwidth assumption: doubling it narrows the gap but leaves ours slower at every
projected scale. Cutting bytes per cell (O-016, O-015, A-004) is needed, not just a faster network.

**Next:** T-020 §1 and §5 quote this line; the O-016/O-015/A-004 projections (orch 12:15 UTC).
