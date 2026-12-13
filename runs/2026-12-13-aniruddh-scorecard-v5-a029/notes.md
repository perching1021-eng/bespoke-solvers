# Run: scorecard-v5-a029 (scorecard v5: v4 + A-026 + A-028, run.dims auto with the node's α/β, replicated on 2 machines, A-029)

**Question:** Main 4a55a18 adds A-026 (mixed multigrid: the FP64 outer loop's passes fused, bitwise identical) and A-028 (the multigrid
grid chooser by modelled compute + halo) to v4's configuration. With the node's α/β as machine config, is it still CLAIMABLE, and by how
much does each change move each point?

**Setup** (pre-registered in A-029, approved by orch 2026-12-13 03:18 UTC):
- `python3 bench/score.py --manifest manifest.json`, with `bench/score.py` and the spec at main 4a55a18 (spec v1 sha256:97270f69751e,
  unchanged since v2). `card.txt` is the output, `card.json` the `--json` form, and `build_manifest.py` builds the manifest.
- **build:** main 4a55a18 (`solvers/` = b428d5a), with v4's keys (multigrid, 2 fixed V(2,1) cycles, `mg_precision=mixed`) and
  `run.dims auto` with `run.grid_alpha_s=5e-7`, `run.grid_beta_s_per_byte=4.7e-10`. β = 8 ranks / (33.8 GB/s triad,
  `t008-triad-lab-12900k`, / 2), α = the model's assumed intra-node latency. The picks do not change for β from 4e-11 to 1e-9 or α
  from 0.5 to 2 µs.
- **gates:** v4's records (`a025-v4-acc-60x76x90-lab-12900k-2`, `a025-v4-h590-90x114x135-lab-12900k`,
  `a025-v4-ref2-90x114x135-lab-12900k-2`). They are reused because step 0 (`a029-v5-step0-lab-12900k`) showed, for each gate's
  configuration and machine, the same grid and a bitwise-identical `restart.bin` (v4 a43b709 against v5). The card's §1–§2 are
  byte-identical to v4's.
- **perf:** ours `a029-v5perf-lab-12900k` (d1 job 334) and `a029-v5perf-lab-12900k-4` (lab-4 job 179). pimpleFoam: v4's series (d1 v2
  jobs 130/137; lab-4 job 210), confirmed by the pre-registered control in each perf record (x16 np 4, 3 + 3 runs; d1 −0.33 %, lab-4
  −0.14 % against ±3 %; both series stand).
- **dt:** ours 0.174837 (the accuracy run's), pimpleFoam 0.2. **§4:** not in the card, as in v3/v4; the multigrid projection is
  `o017-layout-projection-v8c`.

**Result:**
- accuracy PASS | holdout PASS | refinement PASS | perf+replication PASS (2 machines, disagreement 2 %, limit 25 %) → **CLAIMABLE**.
- **Headline** (x16, np 4), cost per eddy turnover: **1.51×** on `aniruddh-lab-12900k` and **1.54×** on `aniruddh-lab-12900k-4`
  (v4: 1.43× on both).

| size | np 1 / 2 / 4, v5 d1 | v5 lab-4 | v4 d1 | v4 lab-4 |
|---|---|---|---|---|
| stock | 0.92 / 0.83 / 0.75× | 0.91 / 0.83 / 0.76× | 0.90 / 0.82 / 0.72× | 0.90 / 0.81 / 0.73× |
| x4 | 1.06 / 1.12 / 1.12× | 1.06 / 1.12 / 1.14× | 1.04 / 1.12 / 0.97× | 1.03 / 1.11 / 0.99× |
| x16 | 1.25 / 1.47 / 1.51× | 1.21 / 1.46 / 1.54× | 1.22 / 1.42 / 1.43× | 1.17 / 1.42 / 1.43× |

- Grids (v4 → v5): np 1 1x1x1 throughout. np 2: stock 2x1x1 (same); x4 2x1x1 → 1x1x2; x16 1x1x2 (same). np 4: stock and x4 4x1x1 →
  2x1x2; x16 2x1x2 (same).

**Which change moved what** (ours' time per step, v5 / v4, median of 5; the pimpleFoam side is unchanged, as the control shows):
1. **Where the grid is unchanged** (np 1 everywhere, stock np 2, x16 np 2 and 4), the change is A-026 alone.

   | point | d1 | lab-4 | A-026's own A/B (`a026-mg-fuse-lab-12900k-2`, lab-2) |
   |---|---|---|---|
   | x16 np 4 | −5.1 % | −7.2 % | −5.3 % (the card's pre-registered prediction: −5 %) |
   | x16 np 2 | −3.2 % | −2.8 % | — |
   | x16 np 1 | −2.5 % | −2.6 % | −2.2 % |
   | x4 np 1 | −2.5 % | −2.1 % | — |
   | stock np 1 | −1.7 % | −2.0 % | — |
   | stock np 2 | −0.8 % | −1.5 % | (stock np 5: −2.1 %) |

   - At x16 np 4 on d1 the card matches A-026's A/B.
   - Lab-4's extra 2 points come from v4's side. v4's lab-4 `poisson_solve` at x16 np 4 was 4 % slower than d1's (259.8 vs
     250.1 ms per step; spread 4.1 %, v4's widest). v5's two solves agree (220.7 vs 223.2 ms).
   - The solve went from 250.1 to 223.2 ms on d1 (−10.7 %; A/B −10.9 %). The rest of the step is unchanged (momentum 154.0 / 153.8 ms,
     sgs 30.9 / 30.9 ms, halo 8.4 / 8.4 ms).
2. **Where the grid changed at np 4** (stock and x4: 4x1x1 → 2x1x2), the grid's share comes from A-027's same-binary pairs on lab-4
   (`a027-blockshape-lab-12900k-4`, v4's binary a43b709). The rest is A-026.

   | point | v5 / v4 step, d1 / lab-4 | grid alone (A-027 s41→s22, x41→x22) | A-026 = ratio / grid, d1 / lab-4 |
   |---|---|---|---|
   | stock np 4 | 0.969 / 0.964 | 0.970 (solve 1.093, halo 0.670, momentum 0.892) | 0.999 / 0.994 |
   | x4 np 4 | 0.870 / 0.872 | 0.902 (solve 1.042, halo 0.339, momentum 0.929) | 0.964 / 0.967 |

   - For the solve timer alone (A-026 acts only there), v5 / v4 is 1.092 / 1.077 at stock and 0.920 / 0.942 at x4. Dividing by the grid's
     solve ratio gives A-026 at 0.999 / 0.985 (stock) and 0.883 / 0.904 (x4).
   - **x4 np 4:** the grid gives −10 % of the step; it cuts the halo by two thirds and costs 4 % more solve. A-026 gives −3.3 to −3.6 %.
     Together: 0.97× → 1.12–1.14×. The x4 np 4 dip in v4, slower than np 2 against pimpleFoam, is gone.
   - **stock np 4:** the grid gives −3 %. A-026's share is not resolved there (−0.1 to −0.6 % of the step, inside the 1.4–1.6 %
     spread). That fits A-026 being smallest in cache (stock np 5 A/B: −2.1 %).
3. **x4 np 2** (2x1x1 → 1x1x2): −0.4 % / −0.7 %. A-028's pair x21→x12 measured 1x1x2 1.7 % slower, so A-026 is about −2 % here. This pair is
   the one of A-028's 7 fitted pairs whose winner the model gets wrong (A-028 notes): picking 1x1x2 costs about 1.7 % at this point.

**Reading:**
- v5 replaces v4 as the claimable card. The headline is 1.51× / 1.54× (x16 np 4).
- On one node, both machines beat pimpleFoam at x4 and x16 at every np. Stock (410 k cells) stays below 1 (0.75–0.92×), as in v4.
- Ours at x16 np 4 went from 587.3 to 557.1 ms per step on d1 (−5.1 %). pimpleFoam's control there is within 0.33 % of its series.
