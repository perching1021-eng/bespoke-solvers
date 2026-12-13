# Run: a033-v6perf-lab-12900k (scorecard v6's timing series on d1, with the pre-registered pimpleFoam control)

**What:**
- Queue job 336 on `aniruddh-lab-12900k` (d1). Script `336-X-a033-perf-d1.sh`, log `job-336.log`.
- Build: **main 4ce3d82** (`commit.txt`; v5 + A-030 fused red-black sweep pair + A-031 residual restricted row by row + A-032 projection in
  fewer passes, all bitwise identical), the exact commit from `a033.bundle` (orch, 06:15 UTC), `-Werror`, build directory
  `results/build-perf-a033` (ctest in step 0, `a033-v6-step0-lab-12900k`).
- v5's harness and keys unchanged: `MESH=60x76x90 DIMS=auto OURS_ONLY=1 VARIANT=mgf2m6`, multigrid with 2 fixed V(2,1) cycles,
  `mg_precision=mixed`, `run.grid_alpha_s=5e-7`, `run.grid_beta_s_per_byte=4.7e-10` (`perf.txt` has the full command). stock / x4 / x16 at
  np 1/2/4 on P-cores, 5 repeats.
- The grids chosen (`ours-* npN-t1-r0` lines in the log) match step 0's pre-registered picks: 1x1x1 at np 1; 2x1x1 (stock), 1x1x2 (x4, x16)
  at np 2; 2x1x2 at np 4.
- **pimpleFoam control** (as in v5): x16 np 4, v4's recipe, 3 runs before ours' series (`ofctl-pre/`) and 3 after (`ofctl-post/`); the
  median of the 6 must be within ±3 % of the series value the card uses.

**Result** (median ms per step, the scorecard's basis; spread = (max − min)/median, from `perf.txt`; v5 = `a029-v5perf-lab-12900k`, job 334):

| size | np | v6 (this) | spread | v5 | v6 / v5 | predicted (A-033, ±2 %) |
|---|---|---|---|---|---|---|
| stock | 1 | 65.1 | 0.5 % | 67.5 | **0.964** | — |
| stock | 2 | 41.5 | 0.4 % | 43.9 | **0.946** | — |
| stock | 4 | 32.9 | 2.2 % | 34.3 | **0.958** | 0.96 |
| x4 | 1 | 262.8 | 0.3 % | 271.0 | **0.970** | — |
| x4 | 2 | 168.2 | 1.2 % | 174.7 | **0.963** | — |
| x4 | 4 | 123.0 | 1.8 % | 129.8 | **0.947** | 0.949 |
| x16 | 1 | 1064.6 | 0.1 % | 1123.3 | **0.948** | 0.947 |
| x16 | 2 | 655.9 | 0.5 % | 721.9 | **0.909** | — |
| x16 | 4 | 490.0 | 0.9 % | 557.1 | **0.880** | 0.877 |

- **Control:** control runs [0.9584, 0.96, 0.96, 0.96, 0.9616, 0.9621] median 0.96000 s/step vs series 0.96316: -0.33 % -> SERIES STANDS
- Every point passes the record-quality gate (5 repeats, spread ≤ 5 %).
- All four pre-registered points are within ±2 % of the prediction; x16 np 4 is within 0.5 %. The unmeasured stock np 2 point (0.946)
  is just below the "about 0.96–0.97" expected.
- Speedups against pimpleFoam are quoted only from the scorecard (`scorecard-v6-a033`).
