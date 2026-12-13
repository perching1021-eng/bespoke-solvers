# Run: a029-v5perf-lab-12900k (scorecard v5's timing series on d1, with the pre-registered pimpleFoam control)

**What:**
- Queue job 334 on `aniruddh-lab-12900k` (d1). Script `334-X-a029-perf-d1.sh`, log `job-334.log`.
- Build: **main 4a55a18** (`commit.txt`; `solvers/` = b428d5a: v4 + A-026 + A-028), `-Werror`. ctest 12/12 is in step 0
  (`a029-v5-step0-lab-12900k`, the same build directory `results/build-perf-a029`).
- `MESH=60x76x90 DIMS=auto OURS_ONLY=1 VARIANT=mgf2m5`: v4's keys (multigrid, 2 fixed V(2,1) cycles, `mg_precision=mixed`) plus the node's
  machine config `run.grid_alpha_s=5e-7`, `run.grid_beta_s_per_byte=4.7e-10` (pre-registered in A-029; `perf.txt` has the full command).
- stock / x4 / x16 at np 1/2/4 on P-cores, 5 repeats. The grids chosen are in `job-334.log` (the `ours-* npN-t1-r0` lines) and match
  step 0's pre-registered picks: 1x1x1 at np 1; 2x1x1 (stock), 1x1x2 (x4, x16) at np 2; 2x1x2 at np 4.
- **pimpleFoam control** (orch's addition, 03:18 UTC): x16 np 4 with v4's recipe (`run_baseline.sh 4 25 perf-x16`, `--parser openfoam
  --warmup 5`), 3 runs before ours' series (`ofctl-pre/`) and 3 after (`ofctl-post/`). Rule: the median of the 6 must be within ±3 % of
  the pimpleFoam series value the card uses, else that machine's whole pimpleFoam series is re-timed in the same session.

**Result** (median ms per step, the scorecard's basis; spread = (max − min)/median, from `perf.txt`):

| size | np | v5 (this) | spread | v4 (job 327) | v5 / v4 |
|---|---|---|---|---|---|
| stock | 1 | 67.5 | 0.2 % | 68.7 | 0.983 |
| stock | 2 | 43.9 | 0.9 % | 44.3 | 0.992 |
| stock | 4 | 34.3 | 1.6 % | 35.4 | 0.969 |
| x4 | 1 | 271.0 | 0.2 % | 277.9 | 0.975 |
| x4 | 2 | 174.7 | 0.4 % | 175.4 | 0.996 |
| x4 | 4 | 129.8 | 0.6 % | 149.3 | 0.870 |
| x16 | 1 | 1123.3 | 0.3 % | 1151.6 | 0.975 |
| x16 | 2 | 721.9 | 0.2 % | 745.4 | 0.968 |
| x16 | 4 | 557.1 | 0.4 % | 587.3 | 0.949 |

- **Control:** runs 0.9584, 0.9589, 0.9642 (pre), 0.9605, 0.9595, 0.9632 s/step (post); median 0.96000 against the series' 0.96316:
  **−0.33 %, the series stands** (`ofctl-verdict.txt`).
- Every point passes the record-quality gate (5 repeats, spread ≤ 5 %). The largest spread is stock np 4 at 1.6 %.
- Speedups against pimpleFoam are quoted only from the scorecard (`scorecard-v5-a029`).
