# v7 prediction miss: per-kernel split at x16 np 4 vs v6 x4 np 4 (orch 11:22 UTC item 2)

Source: the perf runs' own `run.json` timers (max over ranks, per step, median of the 5 repeats). No new runs.
- v6: `a033-v6perf-lab-12900k{,-4}`, x4 np 4, 2x1x2, 410 400 cells per rank.
- v7: `a036-v7perf-lab-12900k{,-4}`, x16 np 4, 1x1x4, 384 000 cells per rank.
- Separating pick from mesh: lab-2's calibration run x22 (`results/v9cal-m2`, job 354). It is v7's build and mesh at the same cells
  per rank, but on v6's 2x1x2 grid; mpicount is on, n = 3.

**ns per cell per rank per step (d1 / lab-4)**

| kernel | v6 (60x76x90 boxes, 2x1x2) | v7 (40x50x48 boxes, 1x1x4) | v7 / v6 | x22: v7 mesh on 2x1x2 (lab-2) |
|---|---|---|---|---|
| step | 299.6 / 290.4 | 231.4 / 222.0 | 0.772 / 0.765 | 234.3 |
| momentum | 94.9 / 91.1 | 94.1 / 89.0 | 0.99 / 0.98 | 90.7 |
| sgs | 20.4 / 19.1 | 7.7 / 7.2 | 0.38 / 0.38 | 7.2 |
| poisson (incl. solve) | 168.3 / 162.4 | 116.6 / 111.9 | 0.69 / 0.69 | 120.0 |
| poisson_solve | 130.9 / 125.8 | 82.7 / 79.3 | 0.63 / 0.63 | 86.1 |
| halo | 7.9 / 7.6 | 5.4 / 5.2 | 0.69 / 0.68 | 5.9 |
| reduction | 3.2 / 3.1 | 3.1 / 2.9 | 0.98 / 0.95 | 3.1 |

**Where the 23 % went** (d1: −68 ns of 300):
- **Pressure projection, −52 ns (about three quarters).**
  - The solve itself accounts for −48 ns.
  - Most of the drop is the mesh, not the pick: on the v7 mesh, v6's 2x1x2 grid (x22) costs 120.0 ns, against 116.6 / 111.9 on 1x1x4.
    The pick is worth about 3–7 % of the projection. That is from a different machine (lab-2) with the profiler on, so it is an
    estimate.
  - The mesh change is Ny 50 instead of 76 and the 40x48 box. The multigrid hierarchy differs too (the solver's log prints the levels).
    I have not separated these further.
- **SGS, −13 ns (about a fifth). This part of the miss is my error.** v7's build includes A-034 (WALE by rows under `omp simd`,
  #109); v6's build did not.
  - A-034 had its own pre-registered effect: −2.5 to −4.5 % of a step (A-033). I wrote down "build: main with A-034" in v7's
    pre-registration, but applied v6's per-cell cost without that factor.
  - With it, the x16 np 4 prediction would have been about 0.965 x 115.1 = 111 ms on d1. The miss would still be about 20 %.
- **Halo −2.5 ns.** Momentum and the reductions are unchanged per cell.
