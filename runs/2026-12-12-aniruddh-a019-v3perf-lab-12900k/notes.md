# Run: a019-v3perf-lab-12900k (#78's span-aware run.dims auto on d1: scorecard v3's timing series at #78's code; the context line)

**What:**
- Queue job 322 on `aniruddh-lab-12900k` (d1; `job-322.sh`, `job-322.log`). Build f904bed (`commit.txt`), the code of #78 (merged as
  242875c). `-Werror` build, ctest 12/12.
- `bench/perf_channel395.sh` with `MESH=60x76x90 DIMS=auto OURS_ONLY=1 VARIANT=mgf2s`, at the scorecard's multigrid keys:
  `poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`. stock / x4 / x16, np 1/2/4 on P-cores, 5 repeats.
- `ours-*/` hold the bench records.

**Role** (orch, 22:10Z and 22:32Z): scorecard v3 uses the A-021 timing (job 325, main b02603a), fixed in advance. This series is the one
context line for T-020 and the ledger: #78's code before A-021. It also gives A-019's same-machine comparison, which before was against
lab-4.

**Result** (`solvetab.md`, medians of 5). Against #74's grids on the same machine and build line (`a019-v3oldgrids-lab-12900k`):

| series | np | grid, old → new | ms/step, old → new | `poisson_solve` ms/step, old → new |
|---|---|---|---|---|
| stock | 2 | 1x1x2 → 2x1x1 | 75.3 → 63.6 | 37.1 → 24.5 |
| stock | 4 | 2x1x2 → 4x1x1 | 53.9 → 49.7 | 28.4 → 23.0 |
| x4 | 2 | 1x1x2 → 2x1x1 | 284.2 → 262.5 | 128.7 → 102.8 |
| x4 | 4 | 1x1x4 → 4x1x1 | 264.1 → 206.0 | 163.0 → 88.2 |
| x16 | 4 | 1x1x4 → 2x1x2 | 990.5 → 877.5 | 566.7 → 452.6 |

(np 1, and x16 at np 2, keep their grids, and their times agree within 0.4 %.)

- **Same machine:** the span-aware grid makes the step 8–22 % faster at np 2–4. The solve is 19–46 % faster.
- **Against lab-4's job 160** (the same code on an identical desktop, `a019-v3perf-lab-12900k-4`): within 0.2 % at np 1 and 2. At np 4,
  d1 is 3–6 % slower (stock 49.7 vs 46.7, x4 206.0 vs 198.5, x16 877.5 vs 852.8 ms/step).

**Caveats:** one desktop. Not a scorecard.
