# Run: scorecard-v2-o014 (the Phase-1 scorecard, O-014)

**Question:** Is a speedup of our channel395 solver over pimpleFoam claimable under ADR-0007 on the scorecard mesh (60×76×90 per box)?

**Setup:** `python3 bench/score.py --spec bench/eval/spec.json --manifest manifest.json` with `bench/score.py` and the spec at main 647a824
(spec v1 sha256:97270f69751e). The manifest is built by `build_manifest.py` (in this record) from registered records only:
- accuracy `o009-ours-60x76x90-v1` vs `o007-of-consistent`; hold-out `o014-ours-590-g60`; refinement `o014-ours-90x114x135`;
- perf on `aniruddh-lab-12900k`, whole machine idle, thermald-managed power, `clocks.txt` per record: x4/x16 from queue job 130 (main 434e608),
  stock from the single final re-time, queue job 137 (main 647a824, PR #49; solver source identical). Records `perf-{ours,of}-{stock,x4,x16}*-aniruddh-lab-12900k`
  (ours with `m60x76x90`);
- comm and latency from the 16 `o014-comm-*-lab-12900k` records (60×76×90, np 4), so §4's projection uses the scorecard mesh;
- dt: ours 0.173892049 (mean dt of the accuracy run), pimpleFoam 0.2 (stock).
- Superseded stock attempts (not in the manifest): `perf-of-stock-attempt1/2-aniruddh-lab-12900k` (np 4 spread 8.3 %, 7.7 %),
  `perf-ours-stock-m60-attempt1-aniruddh-lab-12900k` (passed; re-timed with pimpleFoam under the same procedure).

**Result:** accuracy PASS | holdout PASS | refinement PASS | perf+replication PASS →
**CLAIMABLE [NOT REPLICATED: 1 machine; quote it as single-machine]**. Headline (x16, np 4): **1.26×** in cost per eddy turnover on
`aniruddh-lab-12900k`. Per point (`card.txt` §3): stock 0.66 / 0.71 / 0.81×, x4 0.73 / 0.85 / 0.97×, x16 0.85 / 1.05 / 1.26× at np 1 / 2 / 4.
§4, PROJECTED with an ASSUMED network: strong 0.77× / 0.44× / 0.31× and weak 0.70× / 0.59× / 0.45× at $10^3$ / $10^4$ / $10^5$ ranks; ours is
network-bandwidth-bound there (12 all-to-alls per step), pimpleFoam compute-bound.

**Conclusion:** On one desktop the claim holds only at the largest size with 2+ ranks; on one rank, and at the smaller sizes, ours costs
more per turnover, because the refinement gate required 60×76×90 (6.8× pimpleFoam's cells per box) and its CFL dt is smaller. The
projection says the advantage reverses at scale unless the transpose bytes are cut (A-004, O-015, A-003's grid choice).

**Next:** T-020 report; Phase-2 communication levers on the cluster (O-002).
