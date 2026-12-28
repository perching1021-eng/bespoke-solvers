---
id: A-010
title: Lagged non-blocking CFL reduction (Iallreduce): hide the 4th per-step Allreduce at scale
status: dropped
owner: 
phase: 1d
module: solvers/channel395/src/case
depends: []
created: 2026-12-12 by aniruddh
updated: 2026-12-28
---

## Goal
Hide the latency of the per-step CFL reduction that A-007 adds (`time.cfl_every 1` adds one `MPI_Allreduce(MAX)` per step: about 4 reductions
per step instead of 3, as `o004-mpi-profile` shows with 843 collectives in 205 steps).

## Why
At $10^4$–$10^5$ ranks one reduction costs about $\lceil\log_2 p\rceil\,\alpha_\text{coll}$, roughly 50 µs with the spec network. That is
5 % of a ~1 ms step, and it is pure latency (T-019 model, orch's review of #18).

## Idea
- Start an `MPI_Iallreduce` of the local max CFL at the end of step $n$, and wait for it at the start of step $n+1$, overlapping it with
  the step's other work.
- The CFL is then one step stale. Cover this with a small safety factor on the target (for example 0.95), and check A-006 convergence
  again.
- It stays deterministic: same order, same result on every rank.

## Done when
- The code is behind a config key (`time.cfl_lag 0|1`), with a bitwise test of `cfl_lag 0` against the current code.
- An mpicount record shows the blocking collectives per step dropping from about 4 to 3.
- The accuracy of `cfl_lag 1` passes the A-006 test against `time.cfl` 1.0.
- `kb/shortlist.md` has a row, judged by the T-019 model.

## Constraints
Sprint O-014: only after a first CLAIMABLE scorecard, and any adopted change re-runs the scorecard.

## Notes log
- 2026-12-12 02:36 UTC aniruddh: created
- 2026-12-13 12:57 UTC aniruddh: A-037 (2026-12-13): on the multigrid route the CFL max can be FUSED into stage 3's bulk all-reduce with no lag (exact: max(m+ + s/dx, m- - s/dx), card global-reductions-per-step); that removes it outright, so it supersedes the lagged Iallreduce. Global all-reduces 7 -> 3 with the mean-shift fusion. Small by counts (-4 to -6 % critical-path rounds at 3e5-1e6).
- 2026-12-14 00:21 UTC aniruddh: Desk check 2026-12-14 (aniruddh, not claimed): at strong 1e6 the v10 step-collective term is 1706 of 9952 us, so one Allreduce of 25 is <1 %; with the A-055 k0 fix (only 4 non-MG global Allreduce per step) still <1 %. Superseded by A-042 on the MG route (kb/shortlist.md A-037 rank 6). Records a055-k0-doublecount-desk (v10_lat_breakdown.log).
- 2026-12-14 03:49 UTC aniruddh: Desk sizing 03:49 UTC (no run): option A-042 removed 3 of 25 per-step collectives and moved the v10 strong projection by +1 % at 1e5 (4.72 -> 4.77) and +2 % at 1e6 (5.17 -> 5.28) (results/a055/record-k0/v10_lat_breakdown.log, record a055-k0-doublecount-desk). Hiding 1 Allreduce is therefore worth <= ~0.3-0.7 % at 1e5-1e6 in v10, and less once A-055 removes the double-counted MG collectives. Not picked now: below the effort (key, stale-CFL safety factor, A-006 recheck). Revisit only if v11 shows collective latency dominating.
- 2026-12-14 04:17 UTC aniruddh: open -> blocked -- frozen by Aniruddh 14 Dec; resume only on his word (orch 04:09 UTC). A-057: lab-4 timing job 479 stopped at 04:18 UTC, rc 143, no result; #173 stays a draft.
- 2026-12-28 14:22 UTC orch: blocked -> dropped -- Not doing (Aniruddh, 28 Dec 2026): channel395 work is closed; the next case is counterflow2d. Can be reopened.
