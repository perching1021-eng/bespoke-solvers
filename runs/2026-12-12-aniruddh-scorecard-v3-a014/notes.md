# Run: scorecard-v3-a014 (scorecard v3: multigrid pressure solve throughout, A-014)

**Question:** Is a speedup over pimpleFoam claimable under ADR-0007 with the multigrid pressure solve (ADR-0009, 2 fixed V(2,1) cycles per
solve, FP64), the asymptotic route, on the scorecard mesh 60×76×90 per box?

**Setup:** `python3 bench/score.py --manifest manifest.json` with `bench/score.py` and the spec at main 228e534 (spec v1
sha256:97270f69751e, unchanged since v2). `card.txt` is the output and `card.json` the `--json` form. The manifest is built by
`build_manifest.py` (in this record; `_doc` in `manifest.json`) from registered records only:
- **accuracy:** 60×76×90 over o009's window (`a014-v3-*`, lab-2 job 319, build 9ac6742, np 3) against `o007-of-consistent`;
- **hold-out:** 590 on 90×114×135 (`a014-v3-h590-90x114x135-lab-12900k`, d1 job 321);
- **refinement:** 90×114×135 (lab-2 job 319);
- **perf:** ours from `a021-v3perf-lab-12900k` (d1 job 325, main **b02603a**, as pre-registered by orch). pimpleFoam is v2's, from the
  same machine and procedure;
- **dt:** ours 0.172113464 (the accuracy run's mean), pimpleFoam 0.2;
- **§4 left out on purpose:** the spec's geometry for ours is the FFT layout. The multigrid projection is O-017's (v4–v6, PROVISIONAL;
  v7 pending).

**Result:** accuracy PASS | holdout PASS | refinement PASS | perf+replication PASS → **CLAIMABLE [NOT REPLICATED: 1 machine; quote it as
single-machine]**. Headline (x16, np 4): **0.96×** in cost per eddy turnover on `aniruddh-lab-12900k`, i.e. ours costs 4 % more than
pimpleFoam there.

| size | np 1 / 2 / 4, v3 (multigrid) | np 1 / 2 / 4, v2 (FFT) |
|---|---|---|
| stock | 0.63 / 0.60 / 0.54× | 0.66 / 0.71 / 0.81× |
| x4 | 0.71 / 0.78 / 0.71× | 0.73 / 0.85 / 0.97× |
| x16 | 0.81 / 0.93 / 0.96× | 0.85 / 1.05 / 1.26× |

Accuracy: $\mathrm{Re}_\tau$ 400.4; every $\varepsilon + 2\sigma$ at most 0.57 of its bar (urms+ 0.107 vs 0.189). Hold-out and refinement PASS on every quantity.

**Reading:**
1. **One node: the multigrid route costs a constant factor; it does not change the scaling class.**
   - On one desktop the FP64 multigrid is slower than the FFT. Out of cache it is DRAM-bound: x16 np 4 `poisson_solve` 441.6 ms/step
     against FFT's ~248, $F$ 1.77 (`a016-x16-mixed-lab-12900k-4`).
   - That one factor accounts for v2 → v3 at the headline point (1.26× → 0.96×).
   - The multigrid was chosen for the projection at $10^3$–$10^6$ ranks (no all-to-all; O-017), not for one node.
2. **Stock np 4 is the sizing rule at desktop scale, not a regression.**
   - 60×76×90 on 4 ranks gives $x$ rows of 15 cells (4x1x1, span 1.09). At np 8, 4x1x2 is the only valid grid (span 1.55).
   - Multigrid needs its block sizes chosen with the mesh (case README; A-022 warns above 1.10). The pre-registered configuration was
     not changed.
3. **Measured since the pre-registered build, not in this card:**
   - A-023 ghost exchange: solve −4.9 % at np 5 (`a023-mg-ghosts-lab-12900k-2`);
   - A-005 vectorised `Channel::rhs`: `momentum` −32 % (in review);
   - A-024 FP32 multigrid cycles: x16 np 4 solve −38 % (accuracy spread test running).
   - Together they target exactly the 1.26 → 0.96 gap. Any new claim needs a new pre-registered card.

**Caveats:** one desktop; pimpleFoam reused from v2 (same machine and procedure); §4 projection not in the card.
