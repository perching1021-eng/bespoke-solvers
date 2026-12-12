# Run: a013-mgxz-lab-12900k-2 (A-013: the multigrid pressure solve on $p_x \times 1 \times p_z$ process grids)

**Question:** does `PoissonMG` give the direct solution when $x$ is split across ranks too (ADR-0009 build steps a/b)? Does the full
solver run on such grids, at what convergence factor, and what does a step cost by layout?

**Setup:**
- lab-2 (`aniruddh-lab-12900k-2`), queue job 301-X (`job.sh`, `job.log`), 2026-12-12 18:39–18:41 UTC.
- Build 7885471 (branch `aniruddh/A-013-mg-xz`) with `-DCH395_WARNINGS_AS_ERRORS=ON`, then the full ctest (`ctest.log`).
- Then `tests/run_tests.sh mg` with its output kept (`tests/`). That includes the new m2-mgxz-4/6/8 (40x50x30 on 2x1x2, 2x1x3, 4x1x2)
  and m2-mg90xz-6 (60x76x90 on 2x1x3). Each solves to $10^{-11}$ and compares with the FFT solve. The FFT runs on its own $x$-pencil grid.
- Then 300-step runs, one after another, from the scorecard restart on 60x76x90. Settings: `time.cfl 1`, `all`, `mg_tol` 1e-1, guess zero.
  One rank per P-core (`--bind-to core --map-by core`).
  - np 6: 1x1x6, 2x1x3, 3x1x2, and `run.dims=auto` (which picks 1x1x6).
  - np 8: 4x1x2.
  - np 4: 2x1x2.
  - FFT at np 6 (auto, 1x6x1) as the reference.
- `summ.md` is made by `results/a012-summ.py` from each run's `run.json` and log. These are single runs, so they are not a benchmark.

**Result:**
- **ctest 12/12 passed.** Every mg test passes (`job.log`).

  | test | grid | hierarchy | factor per V(2,1) | max $\lvert\phi_\text{mg}-\phi_\text{fft}\rvert$ (relative) |
  |---|---|---|---|---|
  | m2-mgxz-4 | 2x1x2 | 40x50x30 > 20x50x10 > 10x50x10 > 2x50x2 | 0.569 | 1.8e-8 |
  | m2-mgxz-6 | 2x1x3 | 40x50x30 > 20x50x15 > 10x50x15 > 10x50x3 | 0.132 | 7.8e-10 |
  | m2-mgxz-8 | 4x1x2 | 40x50x30 > 20x50x10 > 4x50x2 | 0.388 | 4.5e-9 |
  | m2-mg90xz-6 | 2x1x3 | 60x76x90 > 60x76x45 > 30x76x15 > 10x76x15 > 10x76x3 | 0.115 | 5.4e-9 |
  | (A-012) m2-mg-6 | 1x1x6 | 40x50x30 > … > 5x50x30 > 5x50x6 | 0.527 | 3.5e-9 |

  Each test has 0 all-to-alls and one reduction per cycle.
- **The slow factors come where the local block stops the coarsening early.** Domain $4 \times 2 \times 2$, so on 40x50x30
  $\Delta x = 0.1$ and $\Delta z = 0.067$.
  - m2-mgxz-4 and -8: the last step coarsens $x$ and $z$ by 5 at once, from a local 5x5 block to 1x1, which is 25 times fewer
    $x$–$z$ cells. The 5/7 fallback takes it because the coarsest grid would otherwise keep more than 64 $x$–$z$ cells.
  - m2-mg-6 (A-012): $z$ could not coarsen (local 5), so $x$ coarsened alone to 5 cells. That leaves $\Delta x/\Delta z = 12$ before the
    fallback.
  - A single factor-5 step in one direction with the cells near square is fine: m2-mgxz-6 and m2-mg90xz-6 converge at 0.12–0.13, and
    the other A-012 1x1xp tests at 0.11–0.22.
  - Coarse-level agglomeration (ADR-0009 step c) removes the cause: it moves the coarse levels onto fewer ranks and keeps coarsening
    by 2 or 3.
- **300-step runs** (`summ.md`):

  | run | grid | hierarchy | ms/step | ms/solve | cycles/solve | halo calls/step | halo messages / MB per step (rank 0) | all-to-alls/step |
  |---|---|---|---|---|---|---|---|---|
  | fft-np6 | 1x6x1 | (FFT) | 24.74 | 2.81 | – | 10 | 50 / 1.69 | 12 |
  | mg-1x6 | 1x1x6 | … > 5x76x30 > 5x76x6 | 23.57 | 2.29 | 1.00 | 133 | 286 / 7.34 | 0 |
  | mg-2x3 | 2x1x3 | … > 10x76x15 > 10x76x3 | 23.75 | 2.32 | 1.00 | 109 | 436 / 5.85 | 0 |
  | mg-3x2 | 3x1x2 | … > 15x76x10 > 3x76x2 | 23.41 | 2.16 | 1.00 | 109 | 436 / 5.68 | 0 |
  | mg-auto-np6 | 1x1x6 | as mg-1x6 | 23.72 | 2.31 | 1.00 | 133 | 286 / 7.34 | 0 |
  | mg-4x2 (np 8) | 4x1x2 | … > 20x76x10 > 4x76x2 | 21.32 | 2.01 | 1.00 | 85 | 340 / 4.75 | 0 |
  | mg-2x2 (np 4) | 2x1x2 | … > 30x76x10 > 10x76x10 > 2x76x2 | 29.59 | 2.47 | 1.00 | 109 | 436 / 6.68 | 0 |

  - Every solve met 1e-1 in one V(2,1) cycle, even on the layouts whose hierarchy ends in a 5× jump in both
    directions (3x1x2, 4x1x2, 2x1x2). The last residual is 4.5e-2 everywhere.
  - Splitting $x$ cuts the halo bytes and adds messages. At np 6, rank 0 moves 7.3 MB per step on 1x1x6 and 5.7–5.9 MB on 2x1x3 or
    3x1x2, in 286 and 436 messages. All-to-alls per step drop from 12 (FFT) to 0.
  - At np 6 the four mg layouts take 23.4–23.7 ms/step, against 24.7 ms with FFT. The ratio per solve is $F$ = 0.77–0.83. These are
    single runs; the A-012 noise records apply.
  - The time to step 300 and the bulk statistics agree across layouts to $\sim 10^{-5}$ relative. The time at step 300 is
    2097.023–2097.037 for mg and 2096.985 for FFT. They don't agree to round-off, because the hierarchy depends on the layout (the
    local block limits coarsening), so each layout's inexact solve differs within the tolerance. mg-1x6 and mg-auto-np6 (the same grid)
    are bitwise identical.
- **Not shown here:** accuracy over the full window on a grid with $p_x > 1$. `a012-acc2` covers 1x1x5 at the same settings. Scorecard v3
  with `mg` will run on whichever grid the chooser picks.

**Conclusion:** the multigrid solve works on $p_x \times 1 \times p_z$ grids. It gives the direct solution to round-off when run to
tolerance, and needs one cycle per solve at the operating point on every layout tried. ADR-0009 steps a/b are done. The convergence
factor degrades to 0.39–0.57 where the local block stops the coarsening early. That is the case for agglomeration (step c).
