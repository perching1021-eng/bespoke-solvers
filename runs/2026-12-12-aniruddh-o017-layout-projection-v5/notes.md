# Run: o017-layout-projection-v5 (v4 with the multigrid hierarchy's span ratio at the projected grids; A-019 follow-up)

**Question** (orch 21:26Z, on #78): v4 (`o017-layout-projection-v4`) spreads the multigrid's work perfectly over $p$. But where a rank's block
does not divide by the next coarsening factor, the hierarchy agglomerates, and then a level runs on fewer ranks (A-015). Measured on a
desktop: span 1.38–1.58 made the solve not scale (`a019-v3oldgrids-lab-12900k`). What is `PoissonMG::spanRatio` at the grids of the
projection, $10^3$–$10^6$ ranks, and does it change the projection?

**Setup:** no solver runs (laptop, model only).
- `span_projection.py`: a line-by-line Python port of `PoissonMG::spanRatio` / `nextFactors` / `groupSize`, asserted against
  `test_procgrid`'s values (#78).
- The projection's meshes and grids are continuous ($p_z = p / p_x$, $N_x = 60\sqrt{k}$). A real run needs whole boxes of 60x76x90 and an
  integer grid that divides them. Three span sets were evaluated:
  - `span_projection.md`, **naive**: $s \times s$ boxes with $s$ the nearest $2^a 3^b 5^c$ to $\sqrt{k}$; the nearest smooth rank count; the best valid
    grid and the grid nearest the projection's $p_x$.
  - `span_search.txt`, **chosen**: $s$ within ±15 % and the rank count within 0.7–1.4 $p$ chosen for the lowest span.
  - `span_fixedmesh.txt`: the strong mesh **fixed** at 128 x 128 boxes (7680x76x11520, 1.7 % below the projection's problem), only the rank count chosen.
- `span_rows.py`: v4's machinery (model #72 in `results/wt-model`, the scorecard v2 calibration, network ASSUMED), with the multigrid cost
  factor $F_\text{eff} = F \times \text{span}$ at each $p$. This is first order: every level costs alike per cell. The span 1 row reproduces v4 exactly.

**Result:**

Span at the projected scale:

| kind | nominal p | mesh (whole boxes) | coarsest x-z cells | model px (continuous) | p' | best grid, span | model-like grid, span | grids with span <= 1.05 |
|---|---|---|---|---|---|---|---|---|
| strong | 1000 | 7680x76x11520 | 25 | 25 | 1024 | 64x1x16, 1.019 | 32x1x32, 1.024 | 3 of 8 |
| strong | 3000 | 7680x76x11520 | 25 | 45 | 3072 | 192x1x16, 1.020 | 48x1x64, 1.057 | 6 of 16 |
| strong | 10000 | 7680x76x11520 | 25 | 80 | 10240 | 64x1x160, 1.045 | 80x1x128, 1.214 | 4 of 14 |
| strong | 30000 | 7680x76x11520 | 25 | 138 | 30720 | 192x1x160, 1.046 | 128x1x240, 1.048 | 8 of 28 |
| strong | 100000 | 7680x76x11520 | 25 | 256 | 98304 | 768x1x128, 2.033 | 256x1x384, 2.067 | 0 of 6 |
| strong | 300000 | 7680x76x11520 | 25 | 422 | 294912 | 768x1x384, 2.100 | 384x1x768, 2.550 | 0 of 6 |
| strong | 1e+06 | 7680x76x11520 | 25 | 826 | 983040 | 1536x1x640, 3.167 | 768x1x1280, 3.467 | 0 of 8 |
| weak | 1000 | 3840x76x5760 | 25 | 25 | 1024 | 64x1x16, 1.078 | 32x1x32, 1.097 | 0 of 6 |
| weak | 3000 | 6480x76x9720 | 25 | 45 | 2916 | 108x1x27, 1.007 | 54x1x54, 1.026 | 7 of 12 |
| weak | 10000 | 12000x76x18000 | 25 | 80 | 10000 | 200x1x50, 1.022 | 80x1x125, 1.041 | 9 of 15 |
| weak | 30000 | 21600x76x32400 | 25 | 144 | 30000 | 600x1x50, 1.022 | 150x1x200, 1.172 | 6 of 10 |
| weak | 100000 | 38400x76x57600 | 25 | 256 | 98304 | 768x1x128, 2.034 | 256x1x384, 2.067 | 0 of 6 |
| weak | 300000 | 64800x76x97200 | 25 | 446 | 303750 | 1350x1x225, 1.000 | 450x1x675, 1.000 | 10 of 10 |
| weak | 1e+06 | 120000x76x180000 | 25 | 833 | 1000000 | 2000x1x500, 1.041 | 800x1x1250, 1.059 | 3 of 18 |

```
strong p~   10000: best span 1.000 at s 144 (8640x76x12960), p' 12150, grid 270x1x45, 9216 x-z cells/rank (32x288)
strong p~   30000: best span 1.001 at s 128 (7680x76x11520), p' 21600, grid 120x1x180, 4096 x-z cells/rank (64x64)
strong p~  100000: best span 1.002 at s 125 (7500x76x11250), p' 78125, grid 125x1x625, 1080 x-z cells/rank (60x18)
strong p~  300000: best span 1.006 at s 144 (8640x76x12960), p' 218700, grid 540x1x405, 512 x-z cells/rank (16x32)
strong p~ 1000000: best span 1.027 at s 144 (8640x76x12960), p' 874800, grid 1080x1x810, 128 x-z cells/rank (8x16)
weak   p~   10000: best span 1.000 at s 192 (11520x76x17280), p' 8100, grid 180x1x45, 24576 x-z cells/rank (64x384)
weak   p~   30000: best span 1.000 at s 384 (23040x76x34560), p' 24300, grid 180x1x135, 32768 x-z cells/rank (128x256)
weak   p~  100000: best span 1.000 at s 625 (37500x76x56250), p' 78125, grid 125x1x625, 27000 x-z cells/rank (300x90)
weak   p~  300000: best span 1.000 at s 1250 (75000x76x112500), p' 390625, grid 625x1x625, 21600 x-z cells/rank (120x180)
weak   p~ 1000000: best span 1.000 at s 2250 (135000x76x202500), p' 1171875, grid 1875x1x625, 23328 x-z cells/rank (72x324)
strong fixed mesh p~    1000: best span 1.000, p' 900, grid 60x1x15 (128x768 x-z cells/rank)
strong fixed mesh p~    3000: best span 1.000, p' 2700, grid 60x1x45 (128x256 x-z cells/rank)
strong fixed mesh p~   10000: best span 1.000, p' 10800, grid 120x1x90 (64x128 x-z cells/rank)
strong fixed mesh p~   30000: best span 1.001, p' 21600, grid 120x1x180 (64x64 x-z cells/rank)
strong fixed mesh p~  100000: best span 1.003, p' 86400, grid 240x1x360 (32x32 x-z cells/rank)
strong fixed mesh p~  300000: best span 1.015, p' 345600, grid 480x1x720 (16x16 x-z cells/rank)
strong fixed mesh p~ 1000000: best span 1.069, p' 1382400, grid 960x1x1440 (8x8 x-z cells/rank)
```

Projected ratio pimpleFoam / ours (60x76x90, no cuts, injection network; `span_rows.md`):

| span set | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|
| v4 (span 1) | strong | 1.18c | 1.16c | 0.92c | 0.96c | 0.99b | 1.27b | 1.69l |
| v4 (span 1) | weak | 1.15c | 1.15c | 1.16c | 1.16c | 1.16c | 1.16c | 1.16c |
| chosen | strong | 1.17c | 1.15c | 0.92c | 0.96c | 0.99b | 1.27b | 1.68l |
| chosen | weak | 1.13c | 1.15c | 1.16c | 1.16c | 1.16c | 1.16c | 1.16c |
| naive | strong | 1.17c | 1.15c | 0.91c | 0.95c | 0.87c | 1.17b | 1.56l |
| naive | weak | 1.13c | 1.15c | 1.15c | 1.15c | 0.90c | 1.16c | 1.15c |

(ratio = pimpleFoam / ours cost per unit simulated time, PROJECTED; suffix: dominant term of ours, c compute, l latency, b bandwidth)

- **The span is not a problem if the run is sized for the hierarchy.**
  - With the strong-scaling mesh fixed, a rank count whose x-z blocks are $2^a$ cells per side keeps the span ≤ 1.015 up to $3\cdot10^5$ ranks. Examples: 86 400 ranks = 240x1x360, 32x32 per rank; 345 600 ranks, 16x16 per rank.
  - It is 1.069 at 1.38 M ranks (8x8 per rank).
  - With the mesh free within ±15 %, the span is ≤ 1.03 everywhere.
  - Folded in, the projection moves by ≤ 0.02 ("chosen"), so **v4's numbers stand under that condition**.
- **Without that care it does matter.** With the usual $2^k \cdot 3$ rank counts on a $2^7$-box-wide mesh (98 304, 294 912, 983 040), every valid grid
  agglomerates large levels: span 2.0–3.2 at ≥ $10^5$.
  - The projection drops to strong 0.87 / 1.17 / 1.56 at $10^5$ / $3\cdot10^5$ / $10^6$ (v4: 0.99 / 1.27 / 1.69) and weak 0.90 at $10^5$ (v4: 1.16).
  - At $10^4$–$3\cdot10^4$ the halo-cheapest grid can be 1.05–1.21 while the best is ≤ 1.05. `run.dims auto` (#78) picks within 5 % of the best span, so it avoids that case.
- **Run-sizing rule for scale** (case README and T-020): choose the rank count so that each rank's x-z block coarsens at least 3 times before
  agglomerating, for example $2^a$ cells per side. Check `metrics.mg_span_ratio` in the log, which #78 prints at start-up.

**Caveats:**
- First-order model: span scales the whole solve, and agglomeration latency is as in #72. Network ASSUMED.
- The meshes are idealised: square box arrangements, 60x76x90 boxes.
- The desktop measurement (`a020-mg-kernels-lab-12900k-2`) shows that x blocks of 15 also cost kernel efficiency (short rows). The span ratio does not capture that, and at $10^5$+ ranks blocks are 8–32 cells per side.
