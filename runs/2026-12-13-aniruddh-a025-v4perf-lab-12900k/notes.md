# Run: a025-v4perf-lab-12900k (scorecard v4's timing series on d1: multigrid, 2 fixed cycles, mixed precision, vectorised rhs)

**What:**
- Queue job 327 on `aniruddh-lab-12900k` (d1). Script `327-X-a025-perf-d1.sh`, log `job-327.log`.
- Build: the A-025 candidate **a43b709** (`commit.txt`) = main ef251fc + `aniruddh/A-005-rhs-simd` (PR #90) +
  `aniruddh/A-024-mixed-default` (PR #92). `-Werror`, ctest 12/12 (`ctest.log`).
- `bench/perf_channel395.sh` with `MESH=60x76x90 DIMS=auto OURS_ONLY=1 VARIANT=mgf2m`, at the gate runs' keys: `poisson.solver=mg`,
  `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`, `mg_precision=mixed`, `time.cfl=1.0` (`perf.txt`).
- stock / x4 / x16 at np 1/2/4 on P-cores, 5 repeats. `ours-*/` hold the bench records.
- The pimpleFoam side on this machine is v2's (jobs 130/137, the same procedure).
- Pre-registration: task A-025.

**Result** (median ms per step, the scorecard's basis; v3 = `a021-v3perf-lab-12900k`, b02603a, FP64 multigrid, scalar `rhs`):

| size | np | v3 | v4 | change |
|---|---|---|---|---|
| stock | 1 | 97.7 | 68.7 | −29.7 % |
| stock | 2 | 59.6 | 44.3 | −25.8 % |
| stock | 4 | 46.3 | 35.4 | −23.6 % |
| x4 | 1 | 402.5 | 277.9 | −30.9 % |
| x4 | 2 | 249.3 | 175.4 | −29.6 % |
| x4 | 4 | 200.7 | 149.3 | −25.6 % |
| x16 | 1 | 1694.9 | 1151.6 | −32.1 % |
| x16 | 2 | 1119.2 | 745.4 | −33.4 % |
| x16 | 4 | 866.4 | 587.3 | −32.2 % |

All spreads are ≤ 1.1 %.

**Where the gain comes from** at x16 np 4. These are per-step timers, max over ranks, median of the 5 repeats; the timers' `step` is
794 → 538 ms (it excludes the harness's start-up share):
- `poisson_solve` 405 → 250 ms (mixed precision, A-024);
- `momentum` 256 → 154 ms (A-005);
- the rest of `poisson` (divergence, gradient, correction) is about 76 ms in both;
- `sgs` 31 ms in both.

**Caveats:** one desktop (lab-4's series is job 166, `a025-v4perf-lab-12900k-4`). The speedup against pimpleFoam is quoted only from the
scorecard (`scorecard-v4-a025`).
