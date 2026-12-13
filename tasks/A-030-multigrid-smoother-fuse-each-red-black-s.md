---
id: A-030
title: Multigrid smoother: fuse each red-black sweep pair into one pass (wavefront in k, ghost-reading lines after the exchange); bitwise identical
status: done
owner: aniruddh
phase: p1d
module: solvers/channel395/src/core
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

## Goal
Cut the bytes of the multigrid smoother on the fine levels. Out of cache it is bandwidth-bound:
- at x16, the smoother's time per cell at np 4 (4 ranks share the memory bus) is 2.1× that at np 1 (`a025-mg-kernels-x16-lab-12900k-4`:
  6.20 s × 4 against 11.87 s, same build, mixed);
- after A-026 it is 6.34 s of the 15.2 s mixed solve at x16 np 4 (`a026-mg-fuse-lab-12900k-2`), and the solve is 44 % of the step in
  scorecard v5 (`a029-v5perf-lab-12900k`: 223 of 511 ms).

Rule 10: the bound is DRAM bytes per core, which holds on a many-core cluster socket. The weak problem's 1.64 M cells per rank is this x16
block, and the strong range at $10^3$–$3\cdot10^4$ ranks runs out of cache too.

## The one change (bitwise identical by construction)
Each smoothing sweep is two half-sweeps, colour A then colour B, with a ghost exchange before each. Fuse the pair into one pass over the
level:
- for each plane $k$, do colour A's $y$ lines of plane $k$, then colour B's interior lines of plane $k-1$;
- then the ghost exchange, as now;
- then the colour-B lines that read a ghost: $i = 0$, $i = n_x - 1$, and the planes $k = 0$ and $k = n_z - 1$.

Why the values are identical:
- a colour-B line reads only colour-A neighbours, and those are final when it runs;
- colour A at plane $k$ reads colour B at $k \pm 1$ before either is updated;
- the exchange sends only boundary cells, and their colour-B values are deferred, so it sends the same values as now;
- the per-line arithmetic is the same code (one shared line kernel).

The number of ghost exchanges is unchanged. A runtime key `poisson.mg_smooth_fused` (default true if adopted) keeps the old path for the
A/B. A `test_mg` check asserts that fused equals unfused bitwise (mixed and FP64, several layouts).

## Measurement
- **Identity:** `restart.bin` after 100 steps from the scorecard restart, fused vs unfused (same binary), on these paths:
  - fixed 2 cycles mixed, np 1 and np 4;
  - FP64 np 4;
  - tol 1e-2 mixed np 1;
  - warm guess np 1.
  Also ctest with the new `test_mg` check.
- **Timing:** same binary, key on/off, interleaved × 3: x16 np 4 (2x1x2), x16 np 1, x4 np 4 and stock np 4 (auto grids, node α/β as in
  v5). Report `poisson_solve` and `step` (timers off), plus one run each with `poisson.mg_timers` for the kernel split (`smooth`).

## Prediction (written before the run)
- x16 np 4: `smooth` −25 to −45 %, solve −10 to −18 %, step −5 to −8 %.
- x16 np 1: smaller (one rank has the whole bus): `smooth` −5 to −20 %.
- stock np 4 (in cache): about 0 (−3 to +2 %).

## Adopt if
Results are IDENTICAL on every path and x16 np 4's solve gain is larger than its spread. Otherwise reject, with the numbers.

## Notes log
- 2026-12-13 04:12 UTC aniruddh: created
- 2026-12-13 04:12 UTC aniruddh: claimed
- 2026-12-13 04:15 UTC aniruddh: Branch aniruddh/A-030-mg-smooth-fused b2ab5a2 (worktree results/wt-a030): smoothPair + shared smoothLines, key poisson.mg_smooth_fused (default true), test_mg bitwise check. Lab-4 job 180 (results/a030ab): ctest, identity 5 paths (same binary, key off/on), A/B x3 at x16 np4/np1, x4 np4, stock np4 (v5 grids, node alpha/beta), kernel split.
- 2026-12-13 04:36 UTC aniruddh: Job 180 (results/a030ab, lab-4): ctest 12/12, test_mg bitwise check PASS on 10 layouts; identity IDENTICAL on 5 paths. Fused vs two-pass (median of 3): x16 np4 step -5.3 % (545.5 -> 516.4 ms, spreads <= 0.2 %), solve -12.1 %, smooth 6.31 -> 4.50 s (-29 %); x16 np1 step -1.1 %, smooth -7 %; in cache a loss: x4 np4 +0.5 %, stock np4 +1.6 % (solve +3.2 %; deferred single lines). Fix 38879d7: fuse only levels with phi+rhs >= poisson.mg_fuse_min_bytes (default 4 MiB per rank, rule 10 runtime key). Final A/B in job 181 (with A-031).
- 2026-12-13 04:59 UTC aniruddh: claimed -> review -- PR #103; final numbers in a031-residual-restrict-lab-12900k-4 (T1/T0): x16 np4 step 0.945, stock np4 1.001 with the 4 MiB threshold
- 2026-12-13 05:07 UTC orch: review -> done -- PR #103 merged (orch review)
