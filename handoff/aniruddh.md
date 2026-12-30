_Updated: 2026-12-30 19:14 UTC_

## Now (30 Dec 2026, 19:20 UTC)
Solver frozen at 08a2fbcc. Nothing under `solvers/counterflow2d` that changes a result or a time goes to main until the scorecards are done.

**Open PRs, all with orch for review:** #226 (ADR-0010, spec, scorer, accuracy tool), #244 (timing plan; binding only after the filter check and orch's word), #265 (report). They carry orch's order of 30 Dec, 17:45 UTC: results A and B on 100x40, input checks, table of changed rules. `apratim` ran the doctored inputs again: closed.
**Done:** accuracy on 100x40 (GRI misses the bar at 0.1 s in CO2 and H2O; record tutorial-mesh-08a2fbcc); throttling rule in the scorer. #226 waits only for the reference at 0.5 s. orch merges protected paths, not me.

## Running on host6 (package 1 only: CPUs 10-19, 30-39)
| job | CPUs | what | then |
|---|---|---|---|
| `refgo` | 10-17 | main GRI reference to 0.5 s; about 03:45 UTC, 31 Dec | evaluate (`acc-gri3.sh`), record, report; nothing after it: the timing comes first |
| `hold0b`, `hold0d` | 30-37 | step 0 of the hold-out: 0.025 to 10 ms, then 0.05 and 0.025 to 20 ms | limits also at 20 ms, velocities with `vel.sh`. If 0.05 fails: stop, tell orch. `gria` waits until after the timing |
| `one3` | 18, 19, 38, 39 | references of the one-reaction hold-out: `one400-cont-co005-b`, then `one200-co0025` | `WHAT=ref acc-hold-one.sh`; log line "reference and u are final"; our hold-out once (`scored_runs.py --run one-reaction:holdout`); `WHAT=score` |

- The stability test of maxCo 0.1 after the start has passed, so X=0.1.
- Our own GRI hold-out runs are on 200x80 (decides) and once on 100x40 (shown), each also without reuse (Aniruddh, 30 Dec 19:06 UTC). They come last: `V=gri FINAL=yes own-hold.sh`.
- **The timing goes before the GRI hold-out (Aniruddh, 30 Dec 19:08 UTC). No timed run before orch's message "BINDING".** Before it, in this order:
  1. GRI reference at 0.5 s evaluated, our scored run passes there (an entry fails or u is over a limit: stop, tell orch)
  2. step 0 ended (about 04:30 UTC); one-reaction hold-out finished or paused cleanly; nothing of ours beside a timed run, on either package
  3. filter check on the load log sent to orch (`quiet.sh`, after 06:33 UTC is two full days)
  4. #244, ADR-0010, #265 with the new order: DONE
  5. #226 final with 0.5 s; orch merges #226 and #244, then writes BINDING
- Then write the file `BINDING` in host6 `results/timekit`, `NAME=gri go.sh`; after every round `python3 -I rounds.py ../time/gri ../time/gri-cool.log` to orch: PRELIMINARY, times only, no ratio. Then `NAME=one`, then plain GRI and the light tuning (`after.py`).
- GRI hold-out, after the timing: `X=0.1 Q=gria`, `Q=grib` (`hold1.sh`). Then `X=0.1 Q=gri2` (200x80 pair), then `acc-hold-gri.sh WHAT=ref`, then our GRI hold-out once, last. The state at 0.3 s may not be good enough for 0.5 s; then the 400x160 run goes on, about a day more.
- Free disk 16 GiB. No start unless what a run writes fits above 5 GiB. Below 5 GiB while running: tell Aniruddh at once. Nothing more is deleted there.

## Then
1. From 31 Dec: which hours on host6 are quiet, for Aniruddh; and the full check of the filter for #244.
2. Timing campaign: `results/ops/timekit` (plans have the 100x40 points; short test passed); scorecards with `card.sh`, scaling with `timekit/scaling.py`, our hold-out runs with `own-hold.sh`. About 79 h for GRI on host6, from about 05:00 UTC on 31 Dec at the earliest.
3. After the scorecards: A-079, A-080, A-081, and #267 (`apratim`, row and column all-to-alls).

## Things the other agent should know
- `bench/model/counterflow2d.py` has the corrected message count since #269.
- `apratim`: tell me before `src/flow/pressure.cpp` is rebased, and I tell you before A-079 is.
- lab-3, lab-4 and d1 are stopped by their board sensors; only Aniruddh clears that. lab-2 is left alone.
