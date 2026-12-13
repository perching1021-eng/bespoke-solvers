# Run: o014-openmp-layout-lab-12900k (MPI ranks × OpenMP threads per rank on 90×114×135, d1; a one-shot sanity test)

**Why:** ledger §3 quoted "8×1 89.3, 4×2 125.7, 2×4 204.1 ms/step; pure MPI per core kept" from a log line (2026-12-12 05:59 UTC) with
no record (O-018 "register or drop"). These are the test's original outputs, copied from d1 (`results/o014ref2/layout/`). Nothing was
re-run.

**What:**
- d1 (`aniruddh-lab-12900k`), 2026-12-12 ~05:55 UTC (file times are local).
- Build aebcb5f8dc (FFT pressure solve; that day's main). 90×114×135 from the o014ref2 stage-1 restart, 150 steps, the first 5 not timed.
- The 8 P-cores, `--bind-to core`. Each layout's `log.txt`, `run.json`, `restart.txt` and mpirun stdout are under `layout/`. `s2.sh` is
  the stage-2 script that then used the winner.
- `np2.stdout` and `np4.stdout` are the first attempts, which mpirun refused (a mapping error with cpus-per-proc). They were rerun as
  `np2t4` and `np4t2`.

**Result** (time per step, max over ranks, 145 measured steps; one run each, so there is no spread):

| ranks × threads | process grid | ms/step |
|---|---|---|
| 8 × 1 | 1x4x2 | **89.3** |
| 8 × 2 (both hyper-threads) | 1x4x2 | 126.7 |
| 4 × 2 | 1x2x2 | 125.7 |
| 2 × 4 | 1x2x1 | 204.1 |

- Pure MPI with one rank per physical P-core is fastest, by 1.41× over 4 × 2 and 2.29× over 2 × 4. A second hyper-thread per rank costs
  42 % (8 × 2 against 8 × 1).
- Every layout ends at the same time and step (`restart.txt`: t 2130.21, step 18150). The trajectories differ only at rounding level
  (dt 0.133447276799288–9).
- **A sanity test, not a benchmark:** one run per layout, no record-quality gate, the FFT build of 12 December. It supports the
  layout choice (pure MPI per core); it is not a speedup.
