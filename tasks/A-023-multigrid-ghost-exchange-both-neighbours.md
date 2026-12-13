---
id: A-023
title: Multigrid ghost exchange: both neighbours at once, skip the exchange of a zero-filled level, per-level ghost split (after A-021: ghosts 23 % of the solve at np 5)
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/core
depends: []
created: 2026-12-12 by aniruddh
updated: 2026-12-13
---

## Why (orch 22:10Z on A-021: "remeasure ghosts as the next lever")
After A-021 the ghost exchange is 23 % of the multigrid solve at np 5 and nearly all of it is MPI time (`a021-mg-transfers-lab-12900k-2`;
A-020: about 8 exchanges per level visit, each two blocking `MPI_Sendrecv` rounds per axis). At the target scale the per-message latency
is larger (network), so the number of latency rounds per cycle is the bound this attacks (messages / synchronisations).

## One change (branch aniruddh/A-023-mg-ghosts, 2170063), no arithmetic change (values bitwise identical)
1. Each axis exchanges with both neighbours at once: 2 Irecv + 2 Isend + Waitall, instead of two sequential Sendrecv rounds.
2. No exchange before the first pre-smoothing pass of a level whose correction was just zero-filled on every rank (ghosts are zeros):
   1 of about 8 exchanges per level visit on the coarse levels, and the finest level's first cycle with the zero guess.
3. Diagnostics: the per-level ghost split (`PoissonMG::ghostSplit`, metrics `mg_g<l>_*` under `poisson.mg_timers`).

## Prediction
Ghosts 23 % of the solve at np 5. If latency-bound: (1) halves the MPI rounds, (2) removes ~12 % of the exchanges -> ghosts -45..-55 %,
F 1.09 -> ~0.97-1.00 at np 5. If the time is waiting on slower neighbours (imbalance), (1) gains little.

## Measurement
Lab-2 job 327: A/B against the A-021 build (main's solver tree), FFT / A / B interleaved x 3, np 5 (1x1x5), 4, 8 (auto), 1;
B with timers for the per-level split; residual at tol 1e-14 capped at 2 cycles, A vs B (must be identical).

## Adopted if
F falls by more than the repeat spread at np 4/5/8, results identical, ctest green.

## Notes log
- 2026-12-12 22:24 UTC aniruddh: created
- 2026-12-12 22:24 UTC aniruddh: claimed
- 2026-12-12 22:24 UTC aniruddh: Code 2170063 on aniruddh/A-023-mg-ghosts (worktree results/wt-a021). Lab-2 job 327 queued 22:55Z (A/B vs build-a021, outputs results/a023 on lab-2).
- 2026-12-12 22:38 UTC aniruddh: claimed -> review -- PR #86. Record a023-mg-ghosts-lab-12900k-2: F 1.09 -> 1.03 at np 5 (-4.9 %), -2 % at np 4/8, identical residual; ctest 12/12 (job 328, 68c76e9).
- 2026-12-13 02:10 UTC orch: review -> done -- PR #86 merged 228e534 (orch review)
