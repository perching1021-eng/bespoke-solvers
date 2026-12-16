# a072-mg-bytes-residual-desk: why the model under-counts ours' multigrid bytes as np grows (desk, no runs)

- **Question:** v11b's open model item. After the refit, ours' busiest-rank multigrid bytes per cycle are 0.974 / 1.040 / 1.136 × the
  model at np 4 / 16 / 64 (host6 job 021, `o017-layout-projection-v11b`, `structure_constants.json`). What does the model miss?
- **Method:** desk only, on the laptop, no solver runs. I read `solvers/channel395/src/core/poisson_mg.cpp` (main e8ca69a3), rebuilt
  the busiest rank's bytes per level on job 021's tilings (`zface.py`, which uses `bench/model/geometry.py`'s `mg_hierarchy`) and
  refitted the bytes constant on the three points, as `v11b_counts.py` does.

## Two terms the model's bytes formula misses (from the code)
1. **z faces carry the x ghost columns.** `ghosts()` sends whole planes for the z exchange, `D × L.sp` values with
   `L.sp = (nx + 2G) × Ny` and G = 1 (no `mg_ca_smooth`). The model charges `nx × Ny`. The extra share is small on wide blocks (np 4,
   120 cells) and large on the narrow coarse blocks of np 64 (15 and 5 cells wide).
   - Independent confirmation: the measured inter-cycle exchange (one finest-level FP32 exchange per solve) is exactly
     4 B × (2 · 50 · nz + 2 · 50 · (nx + 2)): 87 200 / 44 000 / 22 400 B at np 4 / 16 / 64, as measured.
2. **One more exchange per cycle on a level directly above an agglomeration.** `prolongFrom()` from an agglomerated level scatters
   the correction and returns 0 fresh ghost rings. So the fine level's first post-smoothing sweep cannot skip its exchange, which it does
   after a coarsened level (whose ghosts `prolongFrom` exchanges at the coarse size). A level makes about 6 exchanges per cycle
   (3 pre-smoothing with the zero-phi skip, 1 residual, 1 post-smoothing, plus 1 as the coarse level of a prolongation), so a level
   above an agglomeration is charged 7/6. np 4, 16 and 64 have 2, 4 and 5 such levels with communication.
   - Messages need no change: the fitted per-agglomeration message term (3.2857) already absorbs this exchange.

## Result (`zface.out`)
| bytes model | refit c (B per face cell) | np 4 | np 16 | np 64 (measured / model, busiest rank) |
|---|---|---|---|---|
| as v11b (z faces nx) | 24.641 | 0.974 | 1.040 | 1.136 |
| z faces nx + 2G | 23.758 | 0.982 | 1.025 | 1.085 |
| inter-cycle exchange as its own term (both z-face forms) | 23.647 / 22.802 | 0.971 / 0.979 | 1.043 / 1.028 | 1.150 / 1.099 |
| z faces nx + 2G and ×7/6 above an agglomeration | **23.074** | **0.997** | **1.003** | **1.011** |

The two terms together explain the residual to within about 1 % at every np.

## Effect on v11b (desk sensitivity; `v11bproj_z.py` = `v11bproj.py` + a script-local wrapper, diff in `v11bproj_z.diff`; `proj_z.md`)
PROJECTED, network ASSUMED. Node share, vs fair-timing pimpleFoam:

| row | strong $10^3$ / $3\cdot10^3$ / $10^4$ / $3\cdot10^4$ / $10^5$ / $3\cdot10^5$ / $10^6$ | weak | Decision B strong; weak |
|---|---|---|---|
| v11b primary (as published) | 9.66 / 8.85 / 6.17 / 5.69 / 4.33 / 4.58 / 5.06 | 8.59–8.64 | PASS (1.17); PASS (1.00) |
| corrected multigrid bytes (c 23.074) | 9.70 / 8.90 / 6.19 / 5.66 / 4.22 / 4.43 / 4.84 | 8.63–8.69 | PASS (1.15); PASS (1.00) |
| v11b ×1.136 sensitivity (as published) | 9.52 / 8.66 / 5.97 / 5.46 / 4.16 / 4.43 / 4.94 | 8.39–8.44 | PASS (1.19); PASS (1.00) |

- The correction moves the primary by −4.3 % at strong $10^6$, −3.3 % at $3\cdot10^5$, −2.5 % at $10^5$, and under 1 % elsewhere.
  Decision B still passes.
- At $10^6$ the corrected value (4.84) is below the ×1.136 row (4.94): the under-count does grow beyond ×1.136 there, as the v11b
  caveat said, but only by about 2 %.

## Status and disclosure
- This is a desk diagnosis, done after v11b was published and verified. It is not pre-registered, and the numbers above were computed
  before any model change was proposed. `bench/model/geometry.py` is unchanged: the wrapper is script-local.
- Next, only with orch's approval (protected path): a `bench/model` PR adding the two terms and refitting the bytes constant, with
  v11b re-run as v11b.1. Alternatively, keep this as a disclosed note on v11b.
