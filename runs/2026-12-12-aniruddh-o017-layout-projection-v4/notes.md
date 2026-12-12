# Run: o017-layout-projection-v4 (O-017 projection at the matched-accuracy multigrid operating point, with the as-built model terms)

**Question:** ADR-0009's projection (`o017-layout-projection-v3`) used one V(2,1) cycle per solve ($F$ 0.854). That operating point
shifts the statistics (`a012-spread-m60x76x90`), so scorecard v3 runs at 2 fixed V(2,1) cycles per solve. What does pimpleFoam / ours
project to now, with the multigrid term as built (A-015 agglomeration, #71; model #72)?

**Setup:** no solver runs; `layouts.py` (v3's script) drives `bench/model/geometry.py` from branch `aniruddh/A-015-model-mg` (#72,
`results/wt-model`), with the scorecard v2 calibration, as in v3.
- `mg_measured.json`: $F$ 1.32, 2 cycles per solve, 0.5 reductions per cycle, agglomeration in groups of 4 down to 25 ranks. Its
  `source` field gives the provenance.
- $F$ is from `a012-mg-round3-m60x76x90-lab-12900k-2`, row "fixed 2" at np 5. The solve share $\phi$ and the halo planes per level
  are unchanged from v3.
- Network ASSUMED, as in v3. Two one-factor variants separate the two changes:
  - `scratch-a`: v3's inputs plus the as-built terms;
  - `scratch-b`: tol 1e-2 inputs ($F$ 1.40, 2 cycles) without the as-built terms.

**Result** (60x76x90, no cuts, injection network; all four tables are in `layouts.md`):

| inputs | kind | $10^3$ | $3\cdot10^3$ | $10^4$ | $3\cdot10^4$ | $10^5$ | $3\cdot10^5$ | $10^6$ |
|---|---|---|---|---|---|---|---|---|
| v3: 1 cycle, $F$ 0.854 | strong | 1.37 | 1.37 | 1.13 | 1.23 | 1.39 | 1.93 | 2.75 |
| v3: 1 cycle, $F$ 0.854 | weak | 1.37 | 1.37 | 1.37 | 1.38 | 1.38 | 1.38 | 1.38 |
| a: v3 + as-built terms | strong | 1.37 | 1.37 | 1.13 | 1.23 | 1.39 | 1.92 | 2.73 |
| a: v3 + as-built terms | weak | 1.37 | 1.37 | 1.37 | 1.38 | 1.38 | 1.38 | 1.38 |
| b: tol 1e-2, $F$ 1.40, old terms | strong | 1.16 | 1.14 | 0.90 | 0.94 | 0.98 | 1.26 | 1.67 |
| b: tol 1e-2, $F$ 1.40, old terms | weak | 1.13 | 1.13 | 1.14 | 1.14 | 1.14 | 1.14 | 1.14 |
| **v4: 2 fixed cycles, $F$ 1.32, as built** | strong | **1.18** | **1.16** | **0.92** | **0.96** | **0.99** | **1.27** | **1.69** |
| **v4: 2 fixed cycles, $F$ 1.32, as built** | weak | **1.15** | **1.15** | **1.16** | **1.16** | **1.16** | **1.16** | **1.16** |

- **The model terms barely matter; the operating point does.**
  - The as-built terms (1 reduction per solve, agglomeration, coarsest all-gather over at most 25 ranks) move the ratios by at most
    0.02. The case is compute-bound (suffix `c` in `layouts.md`).
  - Model limits (orch's review of #72): the gather/scatter **bytes** onto the group leaders are neglected (only their latency is
    counted). `reductions_per_cycle` 0.5 is exact at 2 fixed cycles: with `mg_tol 0` the solve does no residual norm, only the one
    single-value sum for the mean shift (`PoissonMG::solve`, the `else if (c >= o_.maxCycles)` branch). The model's default of 1
    per cycle would be pessimistic here.
  - Two cycles per solve instead of one lower every ratio by the compute factor $(1 + \phi(F-1))$: 0.959 → 1.09 at $F$ 1.32.
- **Weak:** 1.15–1.16 and flat from $10^3$ to $10^6$, above pimpleFoam.
  - The v3 "+1 cycle per decade" hedge (weak 1.15 → 0.98) assumed convergence might degrade with $p$.
  - With A-015 the cycle is the 1-rank one on every layout (`a015-agg-tests-lab-12900k-2`), and cycles per solve are flat with mesh
    size (`a012-mg-trend-lab-12900k-2`), so 2 fixed cycles keep their accuracy as $p$ and the mesh grow. That row is kept in
    `layouts.md` only for comparison.
- **Strong** (pimpleFoam $10^9$ cells): above 1 at $\le 3\cdot10^3$ and $\ge 3\cdot10^5$ ranks. About parity (0.92–0.99) at
  $10^4$–$10^5$, where v3 also dipped (1.13). Pushing it above 1 needs a lower $F$.
  - Candidates for an experiment: a mixed-precision (FP32) cycle, V(1,1) at 2 cycles, and fusing the residual with the restriction.
