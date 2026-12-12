# Run: a018-smooth-layout-bench-lab-12900k (A-018 step 1: is the multigrid smoother faster with y slowest?)

**Question:** A-016 (FP32 cycles) cut $F$ by only 5.6 % (`a016-mixed-m60x76x90-lab-12900k-2`). The colour loops vectorise, but each runs
over only one x row of one colour (nx/2 elements). Does storing a level with $y$ slowest, so that one colour of a whole x-z plane is one
long stride-2 loop, make a colour pass at least 2× faster? That was the gate for porting PoissonMG (step 2).

**Setup:** `aniruddh-lab-12900k` (d1), queue job 320b-X (`job-320b-d1.sh`, `job-320b.log`), idle, `taskset -c 2` (one P-core).
`smooth_bench.cpp` (in this record) does one red-black y-line Gauss-Seidel colour pass with PoissonMG::smooth's arithmetic: forward
Thomas elimination, then back substitution, with the x and z neighbours on the right-hand side. It runs in two layouts:
- A, the current one: `(i, j, k)`, x fastest;
- B: `(i, k, j)`, y slowest, odd row stride.

Both layouts refresh ghosts after every pass. Build: g++ -O3 -march=native. Sizes: the level blocks of 60x76x90 on 5 ranks (60x76x18,
60x76x9, 30x76x3, 15x76x1) and on 1 rank (60x76x90, 60x76x45, 30x76x15, 15x76x5). Best of 5 blocks of passes.

**Result** (`bench.txt`; ns per interior cell per colour pass):

| block | FP64 A | FP64 B | A/B | FP32 A | FP32 B | A/B |
|---|---|---|---|---|---|---|
| 60x76x18 | 0.721 | 0.638 | 1.13 | 0.423 | 0.433 | 0.98 |
| 60x76x9 | 0.583 | 0.583 | 1.00 | 0.428 | 0.448 | 0.95 |
| 30x76x3 | 0.864 | 0.815 | 1.06 | 0.788 | 0.712 | 1.11 |
| 15x76x1 | 1.529 | 1.738 | 0.88 | 1.158 | 1.277 | 0.91 |
| 60x76x90 | 0.836 | 0.781 | 1.07 | 0.525 | 0.476 | 1.10 |
| 60x76x45 | 0.783 | 0.725 | 1.08 | 0.503 | 0.455 | 1.10 |
| 30x76x15 | 0.661 | 0.585 | 1.13 | 0.629 | 0.575 | 1.09 |
| 15x76x5 | 1.119 | 1.018 | 1.10 | 0.947 | 0.944 | 1.00 |

- Both layouts give identical values (max difference 0).
- **Layout B gains 0–13 %** (0.88–1.13). The gate was 2×, so **A-018 is rejected**: step 2 (porting PoissonMG) is not worth it.
- **The isolated pass is already fast:** 0.6–0.8 ns per cell in FP64, 0.4–0.5 in FP32 on the larger blocks. FP32 is up to 1.7× faster
  here, yet in the real solve it saved only 5.6 % (A-016). So at np 5 the in-situ solve time is mostly not the smoothing arithmetic.
  The candidates are the halo exchange before every colour pass (each a pair of `MPI_Sendrecv`), the transfers (the prolongation
  loop does not vectorise: `results/a016vec`), and the copies in and out of the solve. A per-kernel timer split is the next measurement.

**Caveats:** one core and a synthetic operator (the channel's grading shape, not its exact coefficients). No MPI: the ghost exchange is a
frozen-value copy.
