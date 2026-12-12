# Run: a021-mg-transfers-lab-12900k-2 (A-021: vectorisable multigrid transfers, A/B against the generic loops)

**Question:** A-020 (`a020-mg-kernels-lab-12900k-2`) found that prolongation takes 17–24 % of the multigrid solve and restriction 11–12 %, and that the
interpolation loop does not vectorise. The change makes both transfers row kernels with the coarsening factor as a compile-time constant (1, 2, 3):
- prolongation blends the two coarse rows in $z$ into a temporary row, then interpolates in $x$;
- restriction accumulates along the row in the same order (bitwise identical).

Prediction: $F$ 1.32 → ~1.08 (np 1), 1.33 → ~1.20 (np 5). Is that what happens, with unchanged results?

**Setup:**
- `aniruddh-lab-12900k-2`, queue job 324 (`job-324.sh`, `job-324.log`), idle, one rank per P-core.
- B = commit 2cbd544 (A-020's timers + this change), `-Werror`, ctest 12/12 (`ctest.log`). A = the A-020 build (41e799c, job 323).
- 60x76x90 from the scorecard restart, `time.cfl 1`, 300 steps (20 warm-up), 2 fixed V(2,1) cycles, timers off. FFT, A and B interleaved, 3 repeats each, at np 1 and np 5 (1x1x5).
- Then B with timers (np 1, 5 and 4 auto) for the new split. One 100-step run each of A and B at `mg_tol 1e-14`, capped at 2 cycles, for the residual after 2 cycles.
- GCC's vectorisation report for `poisson_mg.cpp` under the build's own flags: `vec-optimized-poisson_mg.txt`, and the missed list gzipped.

**Result** (`ab.md`, from `ab.py`, medians of 3):

| np | grid | FFT solve ms/step | A solve | B solve | B/A | F A | F B | step FFT / A / B ms |
|---|---|---|---|---|---|---|---|---|
| 1 | 1x1x1 | 27.25 | 35.94 (35.72–35.97) | 27.00 (26.82–27.10) | 0.751 | 1.32 | 0.99 | 98.5 / 106.9 / 97.9 |
| 5 | 1x1x5 | 8.10 | 10.53 (10.48–11.37) | 8.80 (8.71–9.49) | 0.835 | 1.30 | 1.09 | 27.8 / 29.7 / 28.0 |

| B with timers | solve ms/step | smooth | residual | restrict | prolong | ghosts | coarse | other |
|---|---|---|---|---|---|---|---|---|
| n1-Bt (1x1x1) | 27.05 | 54.9 % | 13.7 % | 7.9 % | 6.0 % | 8.3 % | 0.9 % | 8.3 % |
| n5-Bt (1x1x5) | 8.87 | 36.3 % | 13.3 % | 10.3 % | 4.1 % | 23.4 % | 2.8 % | 10.0 % |
| n4-Bt (4x1x1) | 18.58 | 36.4 % | 8.0 % | 22.2 % | 8.9 % | 15.8 % | 1.3 % | 7.3 % |

n5-A-res: relative residual after 2 cycles (last solve) 5.7961270500e-03, cycles/solve 2
n5-B-res: relative residual after 2 cycles (last solve) 5.7961270500e-03, cycles/solve 2

- **$F$ 1.32 → 0.99 at np 1 and 1.30 → 1.09 at np 5**, better than predicted (1.08 / 1.20).
  - The solve is 25 % (np 1) and 16.5 % (np 5) faster.
  - The step is now level with the FFT path: 97.9 vs 98.5 ms at np 1, 28.0 vs 27.8 ms at np 5.
- **Kernels:**
  - Prolongation falls from 2.56 to 0.485 s at np 1 (5.3×) and from 0.54 to 0.107 s at np 5. It is now below one residual pass (6 % vs 14 % of the solve).
  - Restriction falls from 1.26 to 0.645 s (2.0×) at np 1.
  - The new row loops are vectorised (report lines 481 restriction, 499 prolongation, 618 $z$ blend, 567 scaling); the old interpolation loop was not.
- **Same results:**
  - The relative residual after 2 cycles is 5.7961270500e-3 for both A and B.
  - ctest: convergence factors unchanged (0.113 on 60x76x90, 0.132 on 40x50x30), and layout independence to ≤ 5.4e-17.
  - Values change only at round-off: the prolongation's weights are applied in a different order.
- **What is left (B, np 5):** smoothing 36 %, ghosts 23 % (MPI), residual 13 %, restriction 10 %, other 10 %. At 4x1x1 (np 4), restriction (22 %, the gathers) and short x rows dominate.

**Caveats:** one machine, one mesh. $F$ is the solve alone; the projection's ratios change through $F$ (to be redone as a projection, not quoted from here).
