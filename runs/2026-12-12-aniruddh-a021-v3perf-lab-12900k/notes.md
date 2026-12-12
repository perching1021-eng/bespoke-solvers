# Run: a021-v3perf-lab-12900k (scorecard v3's timing series: main b02603a on d1, multigrid at the ADR-0009 operating point)

**What:**
- Queue job 325 on `aniruddh-lab-12900k` (d1). Script `325-X-a021-v3perf-d1.sh`, log `job-325.log`.
- Build: main **b02603a** (PR #82, A-021; `commit.txt`), `-Werror`, ctest 12/12 (`ctest.log`).
- `bench/perf_channel395.sh` with `MESH=60x76x90 DIMS=auto OURS_ONLY=1 VARIANT=mgf2t`, at the accuracy run's keys:
  `poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`, `time.cfl=1.0` (`perf.txt`).
- stock / x4 / x16 at np 1/2/4, P-cores, 5 repeats. `ours-*/` hold the bench records.
- The pimpleFoam side is v2's (the same machine, as pre-registered).
- **Pre-registered by orch:** v3 times the A-021 code on d1; see `results/eval/scorecard-v3/build_manifest.py`'s `_doc`.

**Result:** `solvetab.md` (first repeat). The scorecard medians, in ms/step, v2 (FFT) → v3 (multigrid FP64):

| size | np | v2, FFT | v3, multigrid |
|---|---|---|---|
| stock | 1 | 93.6 | 97.7 |
| stock | 4 | 31.4 | 46.3 |
| x4 | 4 | 148.0 | 200.7 |
| x16 | 1 | 1648 | 1695 |
| x16 | 2 | 1003 | 1119 |
| x16 | 4 | 662.7 | 866.4 |

- **Where the gap comes from:** at x16 np 4 the multigrid `poisson_solve` is 441.6 ms/step, against FFT's ~248 on lab-4
  (`a016-x16-mixed-lab-12900k-4`, $F$ 1.77).
- That is the out-of-cache, DRAM-bound FP64 multigrid. FP32 cycles (A-024) bring it to 1.10.
- The vectorised `rhs` (A-005, not in this build) takes `momentum` −32 %.

**Caveats:**
- One desktop.
- Stock np 4 runs on 4x1x1 (span 1.09): the sizing rule at desktop scale, explained in the card's notes.
