# Run: scorecard-v4-a025 (scorecard v4: mixed-precision multigrid + vectorised rhs, replicated on 2 machines, A-025)

**Question:** With the configuration we now ship, is a speedup over pimpleFoam claimable under ADR-0007 on the scorecard mesh
60×76×90 per box, and does it replicate on a second machine? That configuration is:
- the multigrid pressure solve at ADR-0009's operating point (2 fixed V(2,1) cycles);
- mixed precision (amendment 2, now the default);
- A-005's vectorised `Channel::rhs`.

**Setup:** `python3 bench/score.py --manifest manifest.json`, with `bench/score.py` and the spec at main 665ced3 (spec v1
sha256:97270f69751e, unchanged since v2). `card.txt` is the output and `card.json` the `--json` form. `build_manifest.py` (in this record)
builds the manifest from registered records only, pre-registered with orch (A-025):
- **build:** candidate a43b709, pushed as `aniruddh/A-025-v4-candidate`. Its `solvers/` tree is b252320, identical to **main 665ced3**'s
  (orch verified). Quote it as main 665ced3.
- **accuracy:** 60×76×90 over o009's window (`a025-v4-acc-60x76x90-lab-12900k-2`, lab-2 job 341, np 3), against `o007-of-consistent`;
- **hold-out:** 590 on 90×114×135 (`a025-v4-h590-90x114x135-lab-12900k`, d1 job 328, np 5);
- **refinement:** 90×114×135 (`a025-v4-ref2-90x114x135-lab-12900k-2`, lab-2 job 341);
- **perf, two machines of the same model:**
  - ours: `a025-v4perf-lab-12900k` (d1 job 327) and `a025-v4perf-lab-12900k-4` (lab-4 job 166), `run.dims auto`;
  - pimpleFoam: v2's d1 series and lab-4's `perf-of-{stock,x4,x16}-aniruddh-lab-12900k-4`, same procedure;
- **dt:** ours 0.174837 (the accuracy run's mean), pimpleFoam 0.2;
- **§4:** not in the card. The spec's geometry for ours is the FFT layout, and the multigrid projection is O-017's (v8 direct).

**Result:**
- accuracy PASS | holdout PASS | refinement PASS | perf+replication PASS (2 machines, disagreement 1 %, limit 25 %) → **CLAIMABLE**.
- **Headline** (x16, np 4), cost per eddy turnover: **1.43×** on `aniruddh-lab-12900k` and **1.43×** on `aniruddh-lab-12900k-4`.
  Ours costs 30 % less than pimpleFoam there.
- Replicated on 2 identical machines (same model).

| size | np 1 / 2 / 4, v4 d1 | v4 lab-4 | v3 (FP64 mg, d1) | v2 (FFT, d1) |
|---|---|---|---|---|
| stock | 0.90 / 0.82 / 0.72× | 0.90 / 0.81 / 0.73× | 0.63 / 0.60 / 0.54× | 0.66 / 0.71 / 0.81× |
| x4 | 1.04 / 1.12 / 0.97× | 1.03 / 1.11 / 0.99× | 0.71 / 0.78 / 0.71× | 0.73 / 0.85 / 0.97× |
| x16 | 1.22 / 1.42 / 1.43× | 1.17 / 1.42 / 1.43× | 0.81 / 0.93 / 0.96× | 0.85 / 1.05 / 1.26× |

- **Accuracy:** $\mathrm{Re}_\tau$ 399.0. Every $\varepsilon + k\sigma$ is at most 0.51 of its bar ($u'^+$ 0.097 vs 0.189).
- **Hold-out** (590): at most 0.64 of the bar ($u'^+$ 0.121 vs 0.189).
- **Refinement:** every quantity is not worse on the refined mesh.

**Reading:**
1. **What moved the headline from 0.96× (v3) to 1.43×:** ours at x16 np 4 went from 866.4 to 587.3 ms/step on d1 (−32 %). pimpleFoam,
   the meshes, the windows and the gates are unchanged. Two changes were measured separately:
   - mixed-precision cycles (A-024): x16 np 4 solve −38 %, `a016-x16-mixed-lab-12900k-4`;
   - A-005's vectorised rhs: `momentum` −48 % at stock np 1, `a005-rhs-split-lab-12900k-4`.

   Their effects on the full step are not separated in this card.
2. **v4 beats v2's FFT card (1.26×) at the headline point on one desktop.** The pressure solve is the multigrid, the asymptotic route
   (no all-to-all), so this is not a trade-off between node speed and scaling any more. At large $p$ the comparison is O-017 v8's
   projection (direct calibration):
   - weak scaling is flat;
   - strong scaling from $10^5$ up is pending the multigrid latency exposure (lab-4 job 170, d1 job 329).
3. **Stock and np 4 are still below 1×:** 0.72–0.73× at stock np 4. That is the layout and sizing effect at desktop scale (15-cell
   $x$ rows), as in v3. A block-shape test is approved for after this card.
4. **Not in this card:** A-026 (PR #94, solve −10.9 % at x16 np 4, `a026-mg-fuse-lab-12900k-2`). Any new claim needs a new card.

**Caveats:**
- Two desktops of the same model (i9-12900K, cooling-limited, thermald). That is replication across machines, not across
  architectures.
- pimpleFoam on d1 is v2's series; lab-4's is its own and agrees within 4 %.
- §4 projection not in the card.
