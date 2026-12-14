# o017-layout-projection-v11.1 (A-064): projection v11.1, PROJECTED, network ASSUMED

- **What:** v11 (`o017-layout-projection-v11`) re-run with only the model fixes of batch D of the external re-audit:
  - **D1:** every reference tiling is one the solver accepts (coarsest multigrid grid ≤ 4096 x-z cells). On the weak side, q is 174, 315 and 549 at 3e4, 1e5 and 3e5, where round(√p) gave meshes PoissonMG refuses (coarsest 29929, 6241 and 18769 cells). A strong mesh the solver refuses now raises an error.
  - **D2:** the coarsest level's prolongation ghost exchange is counted.
- **Pre-registered** before the code was written: `prereg-v111.md`, the message to orch at ~12:21 UTC on 14 Dec, about 10 minutes before this run.
- **Inputs = v11's:** the same calibration, networks, spans, exposure, Δt, rows and spec. v11.1 is therefore on v7's mesh and calibration, like v11, and v11b still waits.
- **Model:** `bench/model/geometry.py` at cb8c5341 (branch `aniruddh/A-064-batch-d-model`, a protected PR; see `model.patch`). Its self-tests 19 and 20 are the regression tests, and main's model fails them.
- **Script:** `v111proj.py`, a copy of v11proj.py with the model path and output directory changed, a v11 comparison and the 3-smooth sensitivity added; sha256 8590e272d8c4…
  - It ran on the laptop on 14 Dec at ~12:32 UTC: desk Python, no solver runs.
  - Outputs: `proj.md`, `proj.json` and `run.log`.
  - With the structure absent it reproduces v10 with a max relative difference of 0.0, which the script asserts.

## Results (R = pimpleFoam / ours, cost per unit simulated time)

| row | strong 1e5 | strong 1e6 | R(1e6)/R(1e5) | weak 1e5 | weak 1e6 | Decision B |
|---|---|---|---|---|---|---|
| v11 primary (node share), published | 5.42 | 6.21 | 1.15 | 11.67 | 11.57 | PASS |
| **v11.1 primary (node share)** | **5.42** | **6.19** | **1.14** | **11.61** | **11.56** | **PASS** (strong and weak) |
| v11.1 raw bytes (sensitivity) | 4.47 | 5.25 | 1.17 | 11.43 | 11.28 | PASS |

## Against the pre-registration
| prediction | measured (primary; raw bytes) | verdict |
|---|---|---|
| weak 3e4, 1e5, 3e5: 0 to −3 % | −0.60 %, −0.49 %, −0.16 % (raw −1.85 %, −0.62 %, −0.10 %) | as predicted |
| other weak points < 1 % (D2 only) | −0.04 % at 3e3, 1e4 and 1e6, 0 at 1e3 (raw ≤ −0.07 %) | as predicted |
| strong: no change from D1; D2 < 1 % | −0.04 % to −0.33 % (raw ≤ −0.45 %), all from D2 (the strong reference mesh is legal) | as predicted |
| Decision B stays PASS | PASS strong (q 1.14) and weak (q 1.00) | as predicted |
| stop if any point moves > 5 % | the largest move is −1.85 % (raw, weak 3e4) | not triggered |

- **Sensitivity (not gated):** with the weak q set to the 3-smooth number nearest √p (all legal), R changes by 0 to −1.39 % against the primary (weak 1e6 11.45, 1e5 11.55).
- **Multigrid structure per point:** see `proj.md` (reference tiling, levels, agglomerations, messages, bytes). The weak coarsest grids are now 29×29 on 174² ranks, 7×7 on 315² and 61×61 on 549².
