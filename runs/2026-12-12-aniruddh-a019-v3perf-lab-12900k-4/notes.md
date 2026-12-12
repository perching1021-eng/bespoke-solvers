# Run: a019-v3perf-lab-12900k-4 (scorecard v3's timing series on the span-aware run.dims auto of #78; second machine)

**What:**
- Queue job 160 on `aniruddh-lab-12900k-4` (`job-160.sh`, `job-160.log`), build f904bed. That commit is the code of #78, merged as 242875c. `-Werror` build, ctest 12/12 (`ctest.log`).
- Then `bench/perf_channel395.sh` with `MESH=60x76x90 DIMS=auto OURS_ONLY=1 VARIANT=mgf2s` and `poisson.solver=mg, mg_guess=zero, mg_tol=0, mg_max_cycles=2`: stock 60x76x90, x4 120x76x180, x16 240x76x360, np 1/2/4, 5 repeats, P-cores pinned (`bindings.txt`).
- Each run's log has the grid choice (`perf.txt` lists them for r0).
- The scorecard's timing input is d1's job 322: pimpleFoam's v2 timing is on d1. This series is the cross-check on a second, identical desktop.

**Result** (`solvetab.md`, medians of 5; `poisson_solve` = timer mean over ranks per timed step):

| series | np | grid | agglomerations | ms/step | poisson_solve ms/step | mg_comm ms/step | repeats |
|---|---|---|---|---|---|---|---|
| stock | 1 | 1x1x1 | 0 | 106.5 | 35.8 | 0.0 | 5 |
| stock | 2 | 2x1x1 | 1 | 63.5 | 24.5 | 1.2 | 5 |
| stock | 4 | 4x1x1 | 2 | 46.7 | 21.4 | 2.2 | 5 |
| x4 | 1 | 1x1x1 | 0 | 436.0 | 151.9 | 0.0 | 5 |
| x4 | 2 | 2x1x1 | 1 | 262.2 | 102.5 | 2.6 | 5 |
| x4 | 4 | 4x1x1 | 2 | 198.5 | 85.0 | 5.0 | 5 |
| x16 | 1 | 1x1x1 | 0 | 1820.2 | 676.2 | 0.0 | 5 |
| x16 | 2 | 1x1x2 | 1 | 1167.7 | 532.6 | 10.2 | 5 |
| x16 | 4 | 2x1x2 | 2 | 852.8 | 447.3 | 14.8 | 5 |

- **Grids picked by #78's auto:**
  - stock: 2x1x1 (span 1.01) at np 2 and 4x1x1 (1.09) at np 4. #74 picked 1x1x2 (1.38) and 2x1x2 (1.40).
  - x4: 2x1x1 (1.00) and 4x1x1 (1.02).
  - x16: 1x1x2 (1.02) and 2x1x2 (1.02).
- **Against the old grids** (`a019-v3oldgrids-lab-12900k`, d1, the same build otherwise):

  | | stock np 2 | stock np 4 | x4 np 2 | x4 np 4 | x16 np 4 |
  |---|---|---|---|---|---|
  | step, ms | 75.3 → 63.5 | 53.9 → 46.7 | 284.2 → 262.2 | 264.1 → 198.5 | 990.5 → 852.8 |
  | `poisson_solve`, ms | 37.1 → 24.5 | 28.4 → 21.4 | 128.7 → 102.5 | 163.0 → 85.0 | 566.7 → 447.3 |

  Those are different machines of the same model; d1's job 322 gives the same-machine comparison.
- **The solve still scales poorly:** np 1 → 4 is 1.67× (stock), 1.79× (x4) and 1.51× (x16). Known causes are in `a020-mg-kernels-lab-12900k-2`:
  - x blocks of 15 halve the smoother's efficiency;
  - ranks wait at the agglomerated levels;
  - the desktop's DRAM bandwidth.

**Caveats:** one machine. No speedup is quoted here; that comes from the scorecard.
