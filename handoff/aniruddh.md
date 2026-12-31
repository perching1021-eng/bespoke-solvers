_Updated: 2026-12-31 03:47 UTC_

## Now
- **The timing is running** on host6, package 1, since 03:35:16 UTC, 31 December: GRI, round one. Plan and harness at cf4ff50c, solver 08a2fbcc. **Nothing of ours may compute on host6 meanwhile, on either package.** Look with `results/ops/on.sh host6 results/ops/peek.sh`, rarely; do not use `tick.sh` (it polls) while the series runs.
- Output on host6: `results/time/gri/`, `gri.out`, `gri-cool.log`; a table of all times: `python3 -I rounds.py ../time/gri ../time/gri-cool.log` in `results/timekit` (PRELIMINARY, times only).
- GRI at 0.5 s: 12 of 12 pass, record `2026-12-31-aniruddh-gri-0p5s`. PR #273 (refinement rule, 0.5 s in ADR-0010): for orch to merge.

## Waiting for orch
1. **Rule for OpenFOAM's first time step** (messages 02:49 and 03:46 UTC): 1e-7 to 1e-8 s moves the one-reaction hold-out's reference at 0.1 s by 3.6e-3, 18 times 1e-6 to 1e-7. Proposal: the largest change of the series counts. Written and tested on the local branch `aniruddh/O-023-first-step-series` in `results/wt-o023b`, no PR.
2. **Step 0 failed at 20 ms** (maxCo 0.05 against 0.025: T 4.0e-2, velocities 10 %; probably the outlets, not an unstable step). Record `2026-12-31-aniruddh-o022-step0-20ms`. **No reference run of the GRI hold-out before orch has answered.**

## Next
- After round one and each further round: the table to orch, times only, **no ratio, no speed-up**. If round one takes much longer than 24 h, one line with the points that are done. Nobody changes a rule, a limit or the plan because of a time.
- Then `NAME=one` with `go.sh`, then `after.py` (light tuning, plain GRI).
- After 06:33 UTC, 31 December: quiet hours of host6 for Aniruddh (`quiet.sh`, light).
- After the timing: `newref.sh` (gria, grib, gric, one; tested with DRY=1), references of the GRI hold-out, their u declared final in the log, our hold-out run once, scorecards. Then #267, A-079, A-080.

## Things the other agent should know
- Frozen: nothing under `solvers/counterflow2d` goes to main that changes a result or a time, until the scorecards are done.
- host6 disk: 7.7 GiB free, stop at 5 GiB. Nothing there is deleted.
- Report: #265, draft, current up to 0.5 s.
