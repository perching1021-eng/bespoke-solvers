# Run: a025-v4perf-lab-12900k-4 (scorecard v4's timing series on lab-4, the identical-hardware cross-check of d1's)

**What:**
- Queue job 166 on `aniruddh-lab-12900k-4` (lab-4). Script `166-X-a025-perf-m4.sh`, log `job-166.log`.
- The same build, harness, keys and points as d1's job 327 (`a025-v4perf-lab-12900k`).
  - Candidate **a43b709** (`commit.txt`), `-Werror`, ctest 12/12 (`ctest.log`).
  - `MESH=60x76x90 DIMS=auto OURS_ONLY=1 VARIANT=mgf2m`, multigrid at 2 fixed V(2,1) cycles with `mg_precision=mixed` (`perf.txt`).
  - stock / x4 / x16 at np 1/2/4 on P-cores, 5 repeats.
- The pimpleFoam side on this machine is lab-4's job 210 series (`perf-of-{stock,x4,x16}-aniruddh-lab-12900k-4`, the same procedure).

**Result** (median ms per step, the scorecard's basis; spread = (max − min)/median):

| size | np | lab-4 | spread | d1 (job 327) | lab-4 / d1 |
|---|---|---|---|---|---|
| stock | 1 | 68.9 | 0.8 % | 68.7 | 1.003 |
| stock | 2 | 44.3 | 1.0 % | 44.3 | 1.001 |
| stock | 4 | 33.5 | 0.6 % | 35.4 | 0.947 |
| x4 | 1 | 277.7 | 1.5 % | 277.9 | 0.999 |
| x4 | 2 | 174.9 | 0.3 % | 175.4 | 0.997 |
| x4 | 4 | 144.1 | 0.2 % | 149.3 | 0.965 |
| x16 | 1 | 1147.0 | 0.4 % | 1151.6 | 0.996 |
| x16 | 2 | 741.5 | 2.8 % | 745.4 | 0.995 |
| x16 | 4 | 586.6 | 4.1 % | 587.3 | 0.999 |

- Lab-4 is within 5.3 % of d1 at every point, and within 0.5 % at every x16 point.
- Every point passes the record-quality gate (5 repeats, spread ≤ 5 %). The largest spread is x16 np 4 at 4.1 %.
- The speedup against pimpleFoam is quoted only from the scorecard (`scorecard-v4-a025`).
