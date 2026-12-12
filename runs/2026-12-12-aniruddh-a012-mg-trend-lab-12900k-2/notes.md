# Run: a012-mg-trend-lab-12900k-2 (A-012: multigrid cycles per solve and cost factor against mesh size)

**Question:** does the number of V-cycles per solve grow with the mesh? This is the projection's "+1 cycle per decade" sensitivity.
How does the cost factor $F$ against the FFT direct solve change with size and with ranks per node?

**Setup:** `test_mg GRID 1,1,NP bench` (cold solves of a random compatible rhs from zero, to $10^{-3}$ and $10^{-6}$ relative residual,
against `PoissonFFT` on the same grid and ranks). Build 7fbd701, the round-3 algorithm: V(2,1), coarsening by 2 or 3, exact coarsest
solve. Meshes 40x50x60, 60x76x90, 120x76x180 and 240x76x360, made with `tools/make_grid.py` (stock $y$ grading). np 1 and 5,
`--bind-to core --map-by core` (one rank per P-core). `aniruddh-lab-12900k-2` (lab-2), queue job 273-X (`job.sh`, `job.log`). One
bench run per point.

**Result** (`summary.md`; V(2,1), maximum factor 3):

| mesh | np | FFT ms per solve | V(2,1) to $10^{-3}$: cycles, $F$ | to $10^{-6}$: cycles, factor per cycle, $F$ |
|---|---|---|---|---|
| 40x50x60 | 1 | 2.025 | 2, 1.97 | 5, 0.048, 4.83 |
| 40x50x60 | 5 | 0.428 | 2, 2.70 | 5, 0.048, 6.64 |
| 60x76x90 | 1 | 8.161 | 2, 1.54 | 5, 0.048, 3.73 |
| 60x76x90 | 5 | 1.869 | 2, 1.69 | 5, 0.048, 4.08 |
| 120x76x180 | 1 | 42.817 | 2, 1.27 | 5, 0.046, 3.08 |
| 120x76x180 | 5 | 14.439 | 2, 1.48 | 5, 0.046, 3.49 |
| 240x76x360 | 1 | 207.157 | 2, 1.20 | 5, 0.046, 2.91 |
| 240x76x360 | 5 | 76.485 | 2, 1.91 | 5, 0.046, 4.55 |

- **Cycles per solve do not grow with the mesh:** 2 to $10^{-3}$ and 5 to $10^{-6}$ on every mesh (16x the cells of 60x76x90 in
  $x$-$z$), with the same factor per cycle. This supports the projection's flat-cycles row. $N_y$ stays at 76 here: the $y$ lines are
  solved exactly, so $N_y$ is not expected to matter, but that is not tested.
- **On one rank, $F$ falls with the mesh** (1.97 → 1.20): the FFT is $O(N \log N)$, the multigrid cycle $O(N)$.
- **With 5 ranks, $F$ is higher**, and on the largest mesh much higher (1.20 → 1.91). Multigrid streams more bytes per cell than the
  FFT, so it suffers more when ranks share the desktop's two memory channels. On the smallest mesh, the per-rank overheads (levels,
  messages) weigh more.

  These are cold random-rhs solves. The real-run $F$ at one cycle per solve is lower: 0.79 / 0.85 at np 1 / 5 on 60x76x90 (record
  `a012-mg-round3-m60x76x90-lab-12900k-2`).
