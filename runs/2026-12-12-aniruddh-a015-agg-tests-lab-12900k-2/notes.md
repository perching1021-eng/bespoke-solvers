# Run: a015-agg-tests-lab-12900k-2 (A-015: PoissonMG agglomeration, layout-independent hierarchy: test results)

**Question:** with the hierarchy taken from the global counts and coarse levels agglomerated onto group leaders, does every
$p_x \times 1 \times p_z$ layout run the 1-rank multigrid (same levels, same cycle, same convergence), and do the solver's layout tests
still pass?

**Setup:**
- lab-2 (`aniruddh-lab-12900k-2`), queue jobs 306 (`job-306.sh`, build c39b5eb) and 307 (`job-307.sh`, build 0ab9151 with the
  tighter thresholds), 2026-12-12 19:40–19:44 UTC.
- Branch `aniruddh/A-015-mg-agglomeration`, built with warnings as errors. ctest 12/12 in both (`a015/ctest.log`, `a015c/ctest.log`).
- The per-test logs in `test-out-307/` are ctest's own, from job 307's final build. They cover `m2-mg*` (test_mg) and
  `m3-dxz-*`/`m4-dlxz-*` (test_m3 decomp mg).
- Ranks are oversubscribed: correctness tests, no timing.

**Result:**
- The hierarchy is the same on every layout (`describe()`, first line of each `m2-mg*` log), with agglomerations where a block stops
  dividing:

  | test | layout | levels |
  |---|---|---|
  | `m2-mg-1` | 1x1x1 | `40x50x30 > 20x50x15 > 10x50x5 > 5x50x5` |
  | `m2-mgxz-8` | 4x1x2 | `40x50x30 > [4x1x2 -> 4x1x1 ranks] > 20x50x15 > [4x1x1 -> 2x1x1 ranks] > 10x50x5 > [2x1x1 -> 1x1x1 ranks] > 5x50x5` |
  | `m2-mg90xz-6` | 2x1x3 | `60x76x90 > 60x76x45 > 30x76x15 > [2x1x3 -> 1x1x1 ranks] > 15x76x5 > 5x76x5` |
  | `m2-mg90-5` | 1x1x5 | no agglomeration needed |

- **Convergence factor per V(2,1)** (check 1, residual to $10^{-11}$):

  | mesh | factor | cycles | max error vs FFT (relative) | layouts |
  |---|---|---|---|---|
  | 40x50x30 | 0.132 | 13 | $7.0\times10^{-10}$ | 1, 2, 3, 6 ranks in $z$; 2x1x2, 2x1x3, 4x1x2 |
  | 60x76x90 | 0.113 | 12 | $3.0\times10^{-9}$ | 1, 1x1x5, 2x1x3 |

  Before A-015 (job 301, record `a013-mgxz-lab-12900k-2`): 0.569 on `m2-mgxz-4`, 0.388 on `m2-mgxz-8`, 0.527 on `m2-mg-6`.
- **New check 3b, layout independence.** 2 fixed V-cycles, and 2 fixed W-cycles, from zero on the layout against a 1-rank solve on
  `MPI_COMM_SELF`. Largest difference: $2.2\times10^{-16}$ (V) and $5.4\times10^{-17}$ (W), relative to $\max|\phi|$. Before the W-cycle fix
  (not run), an agglomerated level would have made $\gamma^2$ coarse visits.
- **Communication:** no all-to-alls, one reduction per cycle. The coarsest all-gather is counted only on ranks holding a multi-rank
  coarsest level. On `m2-mgxz-8`: 312 halo exchanges over 13 cycles.
- **test_m3 decomp mg** (20 steps, `mg_tol` 1e-12) against the 1-rank FFT run: 4.87e-15 (1x1x1), 5.27e-15 (2x1x1), 5.59e-15 (2x1x3),
  5.40e-15 (4x1x2); with WALE 5.32e-15 (2x1x3) and 5.29e-15 (4x1x2); $\max|U|$ 0.22. The test now uses the FFT layouts' $10^{-10}$
  threshold.
- In job 306, the separate `run_tests.sh dxz` pass printed FAIL (`max diff -1`): that job didn't run the 1-rank FFT reference
  (`m3-dec-1`) first. ctest runs the full sequence, and those tests pass there.
