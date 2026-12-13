# Run: a031-residual-restrict-lab-12900k-4 (A-031: residual restricted row by row; and A-030's final A/B with the per-level threshold)

**Questions:**
1. **A-031.** Restricting each fine residual row as soon as it is computed means the fine residual array is never written or read again.
   The result is bitwise identical by construction. Does it cut `residual` + `restrict` as predicted?
   - Pre-registered in A-031 for x16 np 4: `residual` + `restrict` −20 to −40 %, solve −4 to −9 %, step −2 to −4 %.
   - x16 np 1: about half of that. Stock np 4: about 0.
2. **A-030 final.** With the per-level threshold (38879d7, `poisson.mg_fuse_min_bytes` = 4 MiB per rank), is the in-cache loss of the first
   A/B (record `a030-smooth-fused-lab-12900k-4`) gone, with the out-of-cache gain kept?

**Setup:**
- Lab-4 job 181 (`181-X-a031-m4.sh` in `results/a025/jobs/`, log `job-181.log`).
  - Build: branch `aniruddh/A-031-mg-residual-restrict` 4da6f39 (`commit.txt`), stacked on A-030's 38879d7, `-Werror`.
- ctest: 12/12 pass (`ctest.log`).
  - `test-out/m2-mg*.log` hold `test_mg`'s two bitwise checks on 10 layouts: fused smoothing (A-030) and fused residual-restriction (A-031).
  - Each compares fused with two-pass: equal bitwise, with the same exchange count. FP64 and mixed; fixed solves and warm solves to tolerance.
  - All 16 checks PASS in every layout.
- One binary, three configurations:
  - T0: `poisson.mg_smooth_fused=false`, `poisson.mg_restrict_fused=false` (as main).
  - T1: `poisson.mg_restrict_fused=false` (A-030 final: defaults, including the 4 MiB threshold).
  - T2: defaults (A-030 + A-031).
- **Identity:** `restart.bin` after 100 steps from the scorecard restart (60x76x90), restrict off vs on, on 5 paths:
  - fixed 2 mixed cycles at np 1 and np 4;
  - FP64 at np 4;
  - tol 1e-2 at np 1;
  - warm guess at np 1.

  Plus all-off (T0) vs defaults (T2) at np 4.
- **Timing:** T0/T1/T2 interleaved × 3, from laminar, timers off, v5's grids (`grid.dat` of the v5 scorecard records) and node α/β
  (5e-7 s, 4.7e-10 s/B). Pinned `--bind-to core`, `OMP_NUM_THREADS=1`. Points:
  - x16 np 4: 60 steps, 10 warm-up;
  - x16 np 1: 40 / 5;
  - x4 np 4: 150 / 10;
  - stock np 4: 400 / 20.

  Then one run each with `poisson.mg_timers` for T1 and T2 at x16 np 4 and stock np 4 (`k-*`).

**Result:**
- Identity: **IDENTICAL on all 6 comparisons** (5 paths, plus all-off vs defaults).
- Timing (median of 3; spread = (max − min)/median; solve = `poisson_solve` per step, max over ranks):

| point | grid | T0 ms/step (spread) | T1 (spread) | T2 (spread) | T1/T0 (A-030) | T2/T1 (A-031) | T2/T0 | solve T0 / T1 / T2 ms | solve T1/T0 | solve T2/T1 |
|---|---|---|---|---|---|---|---|---|---|---|
| x16-n4 | 2x1x2 | 545.04 (0.1 %) | 515.21 (0.2 %) | 496.53 (0.1 %) | 0.945 | 0.964 | 0.911 | 240.9 / 211.2 / 192.6 | 0.877 | 0.912 |
| x16-n1 | 1x1x1 | 1127.87 (0.1 %) | 1113.86 (0.1 %) | 1091.22 (0.1 %) | 0.988 | 0.980 | 0.967 | 394.7 / 381.6 / 359.3 | 0.967 | 0.941 |
| x4-n4 | 2x1x2 | 125.92 (0.1 %) | 126.31 (0.2 %) | 123.73 (0.3 %) | 1.003 | 0.980 | 0.983 | 52.5 / 52.8 / 50.2 | 1.005 | 0.952 |
| st-n4 | 2x1x2 | 32.36 (0.3 %) | 32.40 (0.2 %) | 32.15 (1.7 %) | 1.001 | 0.992 | 0.994 | 15.1 / 15.0 / 15.0 | 0.998 | 0.996 |

- Kernel split, `mg_k_*_max_s` over the run (T1 → T2):
  - x16 np 4: residual 2.32 → 2.16 s and restrict 1.39 → 0.40 s, so **residual + restrict 3.71 → 2.56 s (−31 %)**.
    - The fused kernel's time counts in `residual`.
    - What is left in `restrict` is the levels that are agglomerated onto fewer ranks, which keep two passes.
    - Other kernels are unchanged: smooth 4.46 / 4.50, prolong 1.60 / 1.58, ghosts 0.80 / 0.81, other 2.75 / 2.75.
    - Solve 10.57 → 9.64 s.
  - Stock np 4: residual 0.69 → 0.79 s and restrict 1.19 → 1.10 s, so residual + restrict 1.88 → 1.89 s (no change). Solve 5.72 / 5.72 s.

**Reading:**
- **A-031 lands inside every pre-registered range.**
  - x16 np 4: `residual` + `restrict` −31 % (predicted −20 to −40 %), solve −8.8 % (−4 to −9 %), step −3.6 % (−2 to −4 %).
  - x16 np 1: step −2.0 %, about half of np 4, as predicted.
  - Stock np 4: −0.8 % step. The T2 spread of 1.7 % is one slow repeat; the kernel split says no change, also as predicted.
  - **No in-cache loss**, unlike A-030 at first. The fused loop does the same per-row work and only drops a store and a reload. In cache those
    cost little, but nothing is added either. So A-031 needs no threshold.
  - x4 np 4 (3.4 MB per rank) gains 2.0 %: the residual array no longer has to stay in cache next to $\phi$ and the rhs.
- **A-030's threshold worked.**
  - Out of cache the gain is kept: x16 np 4 −5.5 % step and −12.3 % solve (first A/B: −5.3 % and −12.1 %); x16 np 1 −1.2 % (−1.1 %).
  - In cache the loss is gone. Stock np 4 is +0.1 % (was +1.6 %); its levels are below 4 MiB, so it runs two passes as main.
  - x4 np 4 is +0.3 % (was +0.5 %). This is within the spreads (0.1–0.2 %): its levels are also below 4 MiB, so T1 runs the same loops as T0.
- **Together (T2/T0): x16 np 4 −8.9 % step (−20 % solve); x16 np 1 −3.3 %; x4 np 4 −1.7 %; stock np 4 −0.6 %.**
  - These are component effects at fixed grids. They are not a scorecard speedup: the v5 scorecard (ADR-0007) is unchanged until a new
    scorecard is run.
- **Next on this kernel table:** `other` (2.75 s at x16 np 4, now more than `residual` alone) is the norms, copies and coarse-level
  set-up. It is the next place to look.
