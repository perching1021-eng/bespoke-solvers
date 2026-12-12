# Run: a021-v3perf-lab-12900k-4 (scorecard v3's timing series with A-021's code on the second, identical desktop)

**What:**
- Queue job 161 on `aniruddh-lab-12900k-4` (`job-161.sh`, `job-161.log`).
- Build 5ed565b (`commit.txt`), the A-021 branch build. Its solver tree is identical to main b02603a (PR #82 merged), which d1's job 325
  times for the scorecard. `-Werror` build, ctest 12/12 (`ctest.log`).
- `bench/perf_channel395.sh` with `MESH=60x76x90 DIMS=auto OURS_ONLY=1 VARIANT=mgf2t`, at the scorecard's multigrid keys:
  `poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`.
- stock 60x76x90, x4 120x76x180, x16 240x76x360; np 1/2/4 on P-cores (`bindings.txt`); 5 repeats; 60 steps from laminar.
- `ours-*/` hold the bench records (`record.json`, `notes.md`).

**Role:** the identical-hardware cross-check of v3's timing (orch, 22:32Z). The scorecard's timing is d1's, because pimpleFoam's v2
timing is on d1. No speedup is quoted here.

**Result** (`solvetab.md`; medians of 5; `poisson_solve` = timer mean over ranks per timed step). Against job 160 on the same machine,
#78's code before A-021 (`solvetab-a019.md`, `a019-v3perf-lab-12900k-4`):

| series | np | grid | ms/step, #78 → A-021 | `poisson_solve` ms/step, #78 → A-021 |
|---|---|---|---|---|
| stock | 1 | 1x1x1 | 106.5 → 97.8 | 35.8 → 27.1 |
| stock | 2 | 2x1x1 | 63.5 → 59.3 | 24.5 → 20.3 |
| stock | 4 | 4x1x1 | 46.7 → 43.6 | 21.4 → 18.4 |
| x4 | 1 | 1x1x1 | 436.0 → 401.5 | 151.9 → 117.3 |
| x4 | 2 | 2x1x1 | 262.2 → 248.5 | 102.5 → 88.8 |
| x4 | 4 | 4x1x1 | 198.5 → 194.2 | 85.0 → 80.3 |
| x16 | 1 | 1x1x1 | 1820.2 → 1694.4 | 676.2 → 548.9 |
| x16 | 2 | 1x1x2 | 1167.7 → 1123.8 | 532.6 → 488.3 |
| x16 | 4 | 2x1x2 | 852.8 → 843.1 | 447.3 → 437.1 |

- **A-021 gains 7–8 % per step at np 1 and 1–7 % at np 4.** The solve is 19–24 % faster at np 1 but only 2–14 % at np 4.
- **The solve does not scale across the desktop's cores at the large sizes.** x16: np 1 → 4 is 1.26× for the solve, against 2.0× for the
  step. x4: 1.46×.
  - The momentum and LES work scale with the cores; the multigrid sweeps over 1.6–6.6 M cells per rank do not. That suggests the
    shared DRAM bandwidth of one desktop socket: two channels for all cores (`bench/machines`).
  - At np 4 on x16 the solve is 52 % of the step.
  - A test of the bandwidth hypothesis is queued: FP32 cycles (A-016, `poisson.mg_precision=mixed`, which halves the bytes) at x16
    np 4 and np 1, lab-4 job 162.
- **stock at np 4 runs on 4x1x1** (x rows of 15 cells), the only grid with span < 1.1 on 60x76x90 at 4 ranks (A-022 sizing rule).

**Caveats:** one desktop, laminar start, 60 steps. These are bench records for the scorecard machinery, not a scorecard.
