---
id: O-013
title: Rank scouted techniques for channel395 and open experiment tasks for the top 5
status: dropped
owner: aniruddh
phase: 1b
module: kb/shortlist.md
depends: [O-011]
created: 2026-12-11 by orch
updated: 2026-12-28
---

## Goal
Turn scouting into speed. Re-rank `kb/shortlist.md` with the latest measured cost fractions (M5 profile, O-004/T-005 when available),
then open an experiment task for each of the **top 5** "Now" rows that isn't queued yet.

## Each experiment task must state
The card; the predicted gain and its basis; the one change; the measurement (`/record-run`: sizes, ranks, repeats, timers); the
accuracy check (ADR-0003 gate against the MKM DNS, profile CSV + halves); and the adopt/reject criterion. Put the task id in the
shortlist's Status column.

## Done when
Five experiment tasks exist with that content, the shortlist is re-ranked, and a `DECISION:` log line names the top 5 and why.
Repeat this re-rank whenever a run record changes a cost fraction by more than ~10 points.

Start after O-011. Re-run once O-012 lands.

## Notes log
- 2026-12-11 16:52 UTC orch: created
- 2026-12-11 17:05 UTC orch: orch: G must be at the TARGET scale (p=1e3-1e4 via bench/model), not laptop 2-rank fractions (CLAUDE.md rule 10, PR orch/portable-optimisation). Re-rank once A-003's transpose timer exists.
- 2026-12-11 18:43 UTC aniruddh: From orch's post-review of O-011: (1) cfl-limited-time-step: C=1 holds only on the stock mesh (a008-z2 vs a008-z2-dt02 outside 2 sigma) -> status 'measured on stock mesh; mesh-dependent -> A-007 CFL target' (A-007 measured: target 1.0 = dt 0.3 accuracy). (2) Redo G with bench/model/project.py fractions at p = 1e3-1e4 (rule 10); likely lifts distributed-tridiagonal-pcr, overlap-transpose-fft, pressure-once-per-rk-step. (3) fourth-order-staggered-xz: proper G estimate (accuracy per point decides the cells needed to pass the gate). Also check Donzis & Aditya JCP volume numbers in O-012 cards.
- 2026-12-13 15:13 UTC aniruddh: claimed
- 2026-12-13 15:13 UTC aniruddh: Overnight 13-14 Dec research block (orch 14:55/14:58 UTC): desktop levers (cell ratio, cost per cell-step, dt) in terms of v7's 15.39 = 17.4 x 1/1.60 x 1.42; new shortlist section + 3-5 tasks; cheap pre-registered probes after O-020.
- 2026-12-28 14:22 UTC orch: claimed -> dropped -- Not doing (Aniruddh, 28 Dec 2026): channel395 work is closed; the next case is counterflow2d. Can be reopened.
