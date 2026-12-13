# Run: a029-v5perf-lab-12900k-4 (scorecard v5's timing series on lab-4, with the pre-registered pimpleFoam control)

**What:**
- Queue job 179 on `aniruddh-lab-12900k-4` (lab-4). Script `179-X-a029-perf-m4.sh`, log `job-179.log`.
- The same build, harness, keys, points and control as d1's job 334 (`a029-v5perf-lab-12900k`): **main 4a55a18** (`commit.txt`;
  `solvers/` = b428d5a), ctest 12/12 in step 0 (`a029-v5-step0-lab-12900k`), `VARIANT=mgf2m5`, node machine config
  `run.grid_alpha_s=5e-7`, `run.grid_beta_s_per_byte=4.7e-10`.
- The grids chosen (`job-179.log`) match step 0's pre-registered picks: 1x1x1 at np 1; 2x1x1 (stock), 1x1x2 (x4, x16) at np 2; 2x1x2 at
  np 4.
- The pimpleFoam side on this machine is lab-4's job 210 series (`perf-of-{stock,x4,x16}-aniruddh-lab-12900k-4`), checked by the control
  below.

**Result** (median ms per step; spread = (max − min)/median, from `perf.txt`):

| size | np | v5 (this) | spread | v4 (job 166) | v5 / v4 | v5 lab-4 / d1 |
|---|---|---|---|---|---|---|
| stock | 1 | 67.5 | 0.9 % | 68.9 | 0.980 | 1.000 |
| stock | 2 | 43.7 | 0.4 % | 44.3 | 0.985 | 0.994 |
| stock | 4 | 32.3 | 1.4 % | 33.5 | 0.964 | 0.941 |
| x4 | 1 | 271.9 | 1.3 % | 277.7 | 0.979 | 1.003 |
| x4 | 2 | 173.7 | 0.4 % | 174.9 | 0.993 | 0.994 |
| x4 | 4 | 125.6 | 0.3 % | 144.1 | 0.872 | 0.968 |
| x16 | 1 | 1116.8 | 0.5 % | 1147.0 | 0.974 | 0.994 |
| x16 | 2 | 720.3 | 0.4 % | 741.5 | 0.972 | 0.998 |
| x16 | 4 | 544.1 | 0.3 % | 586.6 | 0.928 | 0.977 |

- **Control:** runs 0.9547, 0.9532, 0.9542 (pre), 0.9584, 0.9563, 0.9589 s/step (post); median 0.95553 against the series' 0.95684:
  **−0.14 %, the series stands** (`ofctl-verdict.txt`).
- Every point passes the record-quality gate (5 repeats, spread ≤ 5 %). The largest spread is stock np 4 at 1.4 %.
- Lab-4 is within 6 % of d1 at every point, as in v4. Stock and x4 np 4 are 3–6 % faster on lab-4 in both cards. x16 np 4 is 2.3 %
  faster in v5 but was equal in v4: in v4, lab-4's `poisson_solve` there was 4 % slower than d1's (259.8 vs 250.1 ms per step), and
  that point had v4's widest spread (4.1 %). In v5 the two solves agree (220.7 vs 223.2 ms).
- Speedups against pimpleFoam are quoted only from the scorecard (`scorecard-v5-a029`).
