# Multigrid kernel fusion: one pass per red-black sweep (wavefront), residual fused into restriction

- **Category:** 4 (memory: loop fusion, cache blocking), 2 (multigrid)
- **Kind:** technique
- **Evidence level:** (a) verified in our code (`a030-smooth-fused-lab-12900k-4`, `a031-residual-restrict-lab-12900k-4`); papers claimed
  (Williams et al. SC12; Basu et al. 2014)
- **Novelty:** established. Both forms are in miniGMG/HPGMG, and line-smoother variants are in tensor-product multigrid for anisotropic
  problems (Müller, Scheichl and Vainikko, arXiv 2014).
- **Status:**
  - (a) the wavefront red-black sweep: **adopted (A-030)**, fused only on levels with at least `poisson.mg_fuse_min_bytes` of
    $\phi$ + rhs per rank (default 4 MiB).
    - Measured at x16 np 4: `smooth` −29 %, solve −12.3 %, step −5.5 % (predicted −25 to −45 %, −10 to −18 %, −5 to −8 %).
    - In cache, with the threshold, there is no change (stock np 4 +0.1 %, within noise). Without it there was a small loss (+1.6 %).
  - (b) the residual fused into restriction: **adopted (A-031)**, on every level that is not agglomerated.
    - Measured at x16 np 4: `residual` + `restrict` −31 %, solve −8.8 %, step −3.6 % (predicted −20 to −40 %, −4 to −9 %, −2 to −4 %).
    - It costs nothing in cache (stock np 4 −0.8 %), so it needs no threshold.
  - Both together at x16 np 4: step −8.9 %, solve −20 %.
- **Predicted gain for channel395:**
  - Bound: DRAM bytes of the fine levels of the FP32 multigrid cycles.
  - (a) at the x16 np 4 block (the weak problem's 1.64 M cells per rank): `smooth` −25 to −45 %, solve −10 to −18 %, step −5 to −8 %.
  - (b) about −4 % of the step there.
  - About 0 in cache (stock at np 4; the $10^5$–$10^6$-rank strong points).
  - Basis: Amdahl on the measured shares, with the smoother bandwidth-bound (below).

## Idea
A red-black $y$-line Gauss–Seidel sweep is two half-sweeps, each a full pass over $\phi$ and the rhs. Colour B reads only colour-A
values, so its lines in plane $k-1$ can run as soon as colour A has done planes $k-2$ to $k$. A wavefront in $k$ (colour A at plane $k$,
then colour B at plane $k-1$) keeps about four planes in cache and reads the level once per sweep instead of twice.

With distributed blocks, colour B's lines that read a ghost wait until after the exchange that separates the colours:
- $i = 0$ and $i = n_x - 1$;
- planes 0 and $n_z - 1$.

Nothing else changes, so the results are bitwise identical and the exchange count is unchanged.

(b) does the same for the residual and the restriction. Each fine row's residual goes into a row buffer and is restricted at once, so
the fine-level residual array is never written or read back.

## When it applies (preconditions)
- The smoother's colours depend only on each other (red-black, or any multicolour ordering with a known dependency stencil).
- The level does not fit in cache: the gain is bytes. The working set of the wavefront is about 4 planes of $n_x N_y$ values, which
  fits in L2 for every block we run ($\le$ 240x76: 73 KB per FP32 plane). No hardware constant is involved.
- Blocks are at least $3 \times 3$ in $x$–$z$; smaller levels keep two passes. They are in cache anyway.
- The bound holds at the target (rule 10). A many-core socket gives each core a smaller share of DRAM bandwidth than the 12900K's 4
  busy P-cores do, so bytes per core matter at least as much there.

## Measured (lab-4, 12900K, 4 ranks pinned)
(a) A-030, records `a030-smooth-fused-lab-12900k-4` (first A/B, fused on every level) and `a031-residual-restrict-lab-12900k-4`
(T1/T0: final, with the 4 MiB threshold). Ratios are fused / two-pass.

| point | MB of $\phi$ + rhs per rank (finest level) | step, every level fused | step, with the threshold | solve, with the threshold |
|---|---|---|---|---|
| x16 np 4 | 13.5 | 0.947 | 0.945 | 0.877 |
| x16 np 1 | 54 | 0.989 | 0.988 | 0.967 |
| x4 np 4 | 3.4 | 1.005 | 1.003 (two passes, as main; within noise) | 1.005 |
| stock np 4 | 0.8 | 1.016 | 1.001 (two passes, as main) | 0.998 |

- At x16 np 4, `smooth` goes from 6.31 to 4.50 s (−29 %).
- The in-cache loss came from the deferred colour-B lines. They are done one line at a time, so they are not vectorised across $i$.
- The threshold is a runtime key (rule 10): a machine with a different cache per core sets its own.

(b) A-031, record `a031-residual-restrict-lab-12900k-4`. Three-way A/B, all × 3 interleaved, median spreads ≤ 0.3 % except one stock repeat:
T0 = both off, T1 = (a) only, T2 = (a) + (b).

| point | step T2/T1 (b) | solve T2/T1 | step T2/T0 (a) + (b) |
|---|---|---|---|
| x16 np 4 | 0.964 | 0.912 | 0.911 |
| x16 np 1 | 0.980 | 0.941 | 0.967 |
| x4 np 4 | 0.980 | 0.952 | 0.983 |
| stock np 4 | 0.992 | 0.996 | 0.994 |

- At x16 np 4, `residual` + `restrict` goes from 3.71 to 2.56 s (−31 %).
- What is left in `restrict` (0.40 s) is the agglomerated levels, which keep two passes.
- Unlike (a), (b) adds no work in cache: the same row loop, minus one store and one reload.
- Next on the kernel table: `other` (2.75 s at x16 np 4: norms, copies, coarse set-up) is now larger than `residual`.

## Expected gain and why
- Measured on our code: at x16, the smoother's time per cell at np 4 is 2.1× that at np 1 (`a025-mg-kernels-x16-lab-12900k-4`: 6.20 s
  for a quarter of the cells, against 11.87 s). That is 4 ranks sharing the memory bus, so it is bandwidth-bound.
- After A-026 the x16 np 4 solve splits as follows (`a026-mg-fuse-lab-12900k-2`), and the solve is 44 % of the step in scorecard v5
  (`a029-v5perf-lab-12900k`):

  | kernel | seconds |
  |---|---|
  | `smooth` | 6.34 |
  | `residual` | 2.33 |
  | `prolong` | 1.55 |
  | `restrict` | 1.37 |
  | `ghosts` | 0.88 |
  | `other` | 2.75 |

- (a) halves the smoother's fine-level bytes. If 50–90 % of `smooth` is bandwidth stall, that gives the range above.
- (b) removes one write and one read of the residual per level per cycle. That is about half of `residual` + `restrict` on the fine
  FP32 level; the FP64 outer-loop residual is not fused.

## Costs and risks
- About 60 lines.
- No accuracy risk: bitwise identical, checked by `test_mg` and by restart identity.
- The colour-B lines that read ghosts make a second, partial pass. That is $2/n_x + 2/n_z$ of the lines, about 3 % for 120x180 blocks
  and 25 % for 8x8.
- A later deeper-halo (communication-avoiding) smoother would replace the deferred lines with redundant ghost-layer work. The
  wavefront ordering stays.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| miniGMG (LBNL) | not read (claimed from the SC12 paper and the miniGMG report) | wavefront GSRB and residual–restriction fusion among the single-node optimisations |
| CHiLL on miniGMG (Basu et al.) | not read | the compiler fuses the residual and restriction stencils, matching the hand-tuned version |
| tensor-product multigrid on GPUs (Müller et al.) | not read | vertical line relaxation (as our $y$ lines); restriction fused with the smoother in one kernel |

## How to measure it in our code
- `poisson.mg_smooth_fused` false/true is a runtime A/B in the same binary.
- Watch `poisson_solve` and `step` with timers off, and `mg_k_smooth_s` with `poisson.mg_timers` on.
- Points: x16 np 4 (out of cache, the weak block), x16 np 1, x4 np 4 and stock np 4 (in cache).
- Identity: `restart.bin` after 100 steps on the mixed, FP64, tolerance and warm paths (A-030's pre-registration).

## Used in our solvers
- (a): `solvers/channel395/src/core/poisson_mg.cpp`, `PoissonMG::smoothPair` / `smoothLines` (A-030); keys `poisson.mg_smooth_fused`
  and `poisson.mg_fuse_min_bytes`.
- (b): `PoissonMG::residualRestrict` / `residualRow` (A-031); key `poisson.mg_restrict_fused`.

## References
- S. Williams, D. Kalamkar, A. Singh, A. Deshpande, B. Van Straalen, M. Smelyanskiy, A. Almgren, P. Dubey, J. Shalf and L. Oliker,
  "Optimization of geometric multigrid for emerging multi- and manycore processors", SC12 (2012). Wavefront GSRB, residual–restriction
  fusion, communication-avoiding smoothing. https://crd.lbl.gov/assets/pubs_presos/sc12-mg.pdf
- S. Williams et al., "Implementation and optimization of miniGMG — a compact geometric multigrid benchmark", LBNL report (2012).
  https://escholarship.org/uc/item/32r4p751
- P. Basu, A. Venkat, M. Hall, S. Williams, B. Van Straalen and L. Oliker, compiler-directed transformations for miniGMG (WOSC 2014).
  https://crd.lbl.gov/assets/pubs_presos/wosc14chill.pdf
- E. Müller, R. Scheichl and E. Vainikko, "Petascale elliptic solvers for anisotropic PDEs on GPU clusters", arXiv:1402.3545 (2014)
  (tensor-product multigrid, vertical line relaxation, fused kernels). https://arxiv.org/abs/1402.3545
