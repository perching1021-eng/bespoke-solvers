---
id: O-013
title: Rank scouted techniques for channel395 and open experiment tasks for the top 5
status: open
owner: 
phase: 1b
module: kb/shortlist.md
depends: [O-011]
created: 2026-12-11 by orch
updated: 2026-12-11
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
