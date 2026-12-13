# Run: a030-smooth-fused-lab-12900k-4 (A-030: each red-black sweep pair in one pass; first A/B, before the per-level threshold)

**Question:** Out of cache the multigrid smoother is bandwidth-bound. Does doing each sweep's two colours in one wavefront pass (bitwise
identical by construction) cut it as predicted? Predicted at x16 np 4: `smooth` −25 to −45 %, solve −10 to −18 %, step −5 to −8 %.

**Setup:**
- Lab-4 job 180 (`180-X-a030-m4.sh`, log `job-180.log`). Build: branch `aniruddh/A-030-mg-smooth-fused` b2ab5a2 (`commit.txt`), `-Werror`.
- ctest 12/12 (`ctest.log`). `test-out/m2-mg*.log` hold `test_mg`'s new check: fused = two-pass bitwise, with the same exchange count,
  on 10 layouts (FP64 and mixed, fixed and warm-to-tolerance solves).
- One binary: A = `poisson.mg_smooth_fused=false` (two passes, as main), B = `true` (fused on every level with , n_z \ge 3$).
- **Identity:** `restart.bin` after 100 steps from the scorecard restart (60x76x90) on 5 paths: fixed 2 mixed cycles at np 1 and np 4,
  FP64 at np 4, tol 1e-2 at np 1, warm guess at np 1.
- **Timing:** A/B interleaved × 3, from laminar, timers off, v5's grids and node α/β. Points:
  - x16 np 4: 60 steps, 10 warm-up;
  - x16 np 1: 40 / 5;
  - x4 np 4: 150 / 10;
  - stock np 4: 400 / 20.

  Then one run each with `poisson.mg_timers` at x16 np 4 and np 1 (`k-*`).

**Result:**
- Identity: **IDENTICAL on all 5 paths**.
- Timing (median of 3; spread = (max − min)/median; solve = `poisson_solve` per step, max over ranks):

| point | grid | A ms/step (spread) | B ms/step (spread) | step B/A | solve A → B ms | solve B/A |
|---|---|---|---|---|---|---|
| x16-n4 | 2x1x2 | 545.45 (0.0 %) | 516.36 (0.2 %) | 0.947 | 240.9 → 211.7 | 0.879 |
| x16-n1 | 1x1x1 | 1126.10 (0.2 %) | 1113.92 (0.1 %) | 0.989 | 394.0 → 380.2 | 0.965 |
| x4-n4 | 2x1x2 | 126.09 (0.1 %) | 126.68 (0.3 %) | 1.005 | 52.5 → 52.8 | 1.006 |
| st-n4 | 2x1x2 | 32.18 (0.6 %) | 32.70 (0.2 %) | 1.016 | 15.0 → 15.5 | 1.032 |

- Kernel split, `mg_k_*_max_s` over the run (A → B):
  - x16 np 4: `smooth` **6.31 → 4.50 s (−29 %)**; residual 2.29 / 2.33, restrict 1.38 / 1.37, prolong 1.56 / 1.63, ghosts 0.88 / 0.86,
    other 2.74 / 2.77; solve 14.51 → 12.75 s.
  - x16 np 1: `smooth` 8.10 → 7.52 s (−7 %); the rest unchanged; solve 15.99 → 15.39 s.

**Reading:**
- **Out of cache it works as predicted.** At x16 np 4 (13.5 MB of $\phi$ + rhs per rank on the finest level): `smooth` −29 %, solve −12.1 %,
  step −5.3 %. At np 1 (one rank has the whole memory bus) the gain is smaller: `smooth` −7 %, step −1.1 %.
- **In cache it is a small loss:** x4 np 4 +0.5 % (3.4 MB per rank) and stock np 4 +1.6 % (solve +3.2 %, 0.8 MB per rank).
  - The deferred colour-B lines that read ghosts ( = 0$,  = n_x - 1$) are processed one line at a time, i.e. not vectorised across
    $. At stock's 30x76x45 blocks that is 6 % of the colour-B lines.
  - In cache the second pass these lines replace is cheap.
- **Follow-up (38879d7):** fuse only levels whose $\phi$ + rhs on a rank reach `poisson.mg_fuse_min_bytes` (default 4 MiB). It is
  hardware-dependent (about the last-level cache per rank), so it is a runtime key (rule 10). At x16 np 4 that fuses levels 0 and 1
  (13.5 and 6.8 MB) and not level 2 (1.7 MB). Stock and x4 np 4 run two passes. The final A/B is in job 181 (`a031-*`), together
  with A-031.
