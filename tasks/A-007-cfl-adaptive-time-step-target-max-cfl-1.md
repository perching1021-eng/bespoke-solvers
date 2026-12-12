---
id: A-007
title: CFL-adaptive time step (target max CFL ~1.2) + time-weighted statistics
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/case
depends: [A-006]
created: 2026-12-11 by aniruddh
updated: 2026-12-12
---

## Goal
Make the time step follow a target CFL instead of a fixed `time.dt`, as CaNS does
(`dt = min(cfl * sqrt(3)/max sum|u_i|/dx_i, dtmax)`, re-checked every `icheck` steps). A-006 showed that the accuracy edge on the stock
mesh is max CFL ≈ 1.2 (Δt 0.3). A fixed Δt does not transfer to the hold-outs (O-001: Re_τ 590 and 180, other grids); a target CFL
does.

## Plan
1. Add config keys:
   - `time.cfl`: target max CFL. 0 means fixed Δt (today's behaviour).
   - `time.cfl_every`: how often, in steps, the CFL is re-checked.
   - `time.dt_max`.
2. The CFL max is already one global reduction when computed. Re-checking every 10 steps keeps the reductions per step ≈ 3.1.
3. Statistics: weight each sample by the time it represents, not by the sample count, so a varying Δt does not bias the means.
   The split into halves follows simulated time.
4. Restart: store Δt in `restart.txt` so a continuation is bitwise.
5. Validate:
   - (a) `time.cfl = 1.2` on the stock mesh gives the same statistics as the a006-dt0-3 record within 2σ;
   - (b) the tests are unchanged with `time.cfl = 0`.

## Done when
- The PR (code, reviewed by the other agent) has the tests, a run record and updated READMEs (`src/case`, solver).
- Card `kb/techniques/cfl-limited-time-step.md` is set to adopted.

## Notes log
- 2026-12-11 17:29 UTC aniruddh: created
- 2026-12-11 18:24 UTC aniruddh: claimed
- 2026-12-11 18:50 UTC aniruddh: claimed -> review -- PR #18. target time.cfl 1.0 (= dt 0.3 accuracy, a007-cfl1-0); 1.2 fails U+ (a007-cfl1-2); cfl_every 1 (~1 % cost, a007-cfl-every-cost)
- 2026-12-12 02:06 UTC orch: review -> done -- orch review 2026-12-12: approved (see message 'All pending reviews done')
