_Updated: 2026-12-30 23:57 UTC_

## Now (31 Dec 2026, 00:00 UTC)
Solver frozen at 08a2fbcc. Nothing under `solvers/counterflow2d` that changes a result or a time goes to main until the scorecards are done.

**The timing comes next, before the GRI hold-out** (Aniruddh, 30 Dec). orch's BINDING of 23:10 UTC takes effect by itself when all three hold:
1. GRI at 0.5 s: all twelve entries pass, first-step part in u, asymmetry at most 1 K, velocities within 5 %. Reference ends about 03:45 UTC. `acc-gri3.sh` (new job name), `share.sh`.
2. Nothing of ours computes on host6: pause step 0 (`hold0d`, CPUs 30-37, snapshot every 5 ms) and `first4` (CPUs 18, 19).
3. Binary from a clean clone of 08a2fbcc: checked, holds.
One fails: don't start, tell orch which. All hold: write `BINDING` in host6 `results/timekit`, log "timing started" with the commits of plan and harness (cf4ff50c), `NAME=gri go.sh`.
After every round: `python3 -I rounds.py ../time/gri ../time/gri-cool.log` to orch, PRELIMINARY, times only. One line in between if a round takes much longer than 24 h. Then `NAME=one`, then plain GRI and the light tuning (`after.py`).

**0.1 s is INCOMPLETE for both variants** (record `o022-first-time-step`): OpenFOAM's first time step was missing in u. New references with `deltaT` 1e-7 after the timing, `newref.sh` (Q=gria, grib, gric, one). They count whatever they show.
**Hold-out with one reaction: passes, 40 of 40** (record `holdout-one-reaction-08a2fbcc`).

**PRs:** #226 and #244 merged. Branch `aniruddh/O-023-reference-0p5s` (worktree `wt-o023b`): refinement rule without the first-step part (agreed by orch) and, once there, 0.5 s with GRI; then a PR, orch merges. #265 (report) is a draft and up to date.

## Running on host6 (package 1 only)
| job | CPUs | what |
|---|---|---|
| `refgo` | 10-17 | main GRI reference to 0.5 s |
| `hold0d` | 30-37 | step 0 of the hold-out, 0.025 to 20 ms (0.05 is there). Then: rule at 20 ms, `vel.sh` limit 5 %; if 0.05 fails, stop and tell orch |
| `first3`, `plantest2`, `first4` | 18, 19, 38, 39 | first step 1e-8 at 0.1 m/s, repeat of 1e-6; short test of the GRI timing plan; 1e-8 at 0.2 m/s (needed for u of the GRI hold-out) |

`apratim` waits for a table (10, 20, 50, 100 ms, 1e-6, 1e-7, 1e-8 on 400x160, `fs400.sh`) and the inflow through the outlets (`firststep/m400-*/postProcessing`), for O-034.
Free disk 11.7 GiB; the stop is 5 GiB. Nothing more is deleted there.

## After the timing
1. New references at 0.1 s (`newref.sh`), GRI hold-out references (`X=0.1 Q=gria`, `Q=grib`, `X=0.1 Q=gri2` with `hold1.sh`, all start with 1e-7), `acc-hold-gri.sh WHAT=ref`, log "final", then our GRI hold-out once: `V=gri FINAL=yes own-hold.sh`.
2. Scorecards (`card.sh`), scaling (`timekit/scaling.py`), temperatures per code (`temps.py`).
3. Load log: which hours on host6 are quiet, for Aniruddh (two full days at 06:33 UTC, 31 Dec; `quiet.sh`). Stop the log after the campaign.
4. #267 (`apratim`), A-079, A-080, A-081.

## Things the other agent should know
- `apratim`: tell me before `src/flow/pressure.cpp` is rebased, and I tell you before A-079 is.
- lab-3, lab-4 and d1 are stopped by their board sensors; only Aniruddh clears that. lab-2 is left alone.
