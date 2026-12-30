_Updated: 2026-12-30 10:24 UTC_

## Now (30 Dec, 10:25 UTC)
- **The solver is FROZEN at 08a2fbcc** (orch, 29 Dec 19:15 UTC). Nothing under `solvers/counterflow2d` that changes a result or a time goes to main until the scorecards are done.
- **Scored accuracy runs done**, record `scored-accuracy-08a2fbcc`. Never repeat them; `--again` only after the log line went to orch.
  - GRI: all twelve scored entries pass at 0.1, 0.2 and 0.3 s (records `gri-0p2s`, `gri-0p3s`). 0.5 s waits for the reference.
  - **One reaction: NOT CLAIMABLE**, three misses. It is still timed, without a speed-up.

## Pull requests
- #226 (ADR-0010, draft): only the GRI numbers at 0.5 s are missing, then to orch for approval.
- #244 (timing, draft): approved; binding once the filter's limits are checked against 2 to 3 days of load log and orch has written so.
- #265 (report, draft): open are GRI at 0.5 s, hold-out, timing.

## Running (all host6, nice 19)
- CPUs 10-17, job `refgo`: GRI reference to 0.5 s, `G4-lin-co005-co01-b`. 0.32 s now, 0.5 s about 02:00 to 04:00 UTC on 31 Dec.
- CPUs 30-37, job `hold0b`: step 0 of the GRI hold-out in `holdout/start`. maxCo 0.2 done, 0.1 until about 11:45, 0.05 until about 15:20 UTC.
- Load logger. Summary for Aniruddh due from 31 Dec.

## Next, all agreed with orch
1. Step 0 has 0.2, 0.1, 0.05: `choose_step.py --time 0.01`. If 0.2 or 0.1 qualifies, stop the 0.025 run and log it. **If not: run 0.025 and tell orch before anything else.** Also stop and tell orch if the choice is 0.05 or nothing.
2. Then `hold1.sh Q=gria` (CPUs 30-37; asymmetry at 0.1 s at once, above 1 K: stop, tell orch) and `Q=one2` (CPUs 18, 19, 38, 39).
3. `one2` done: `acc-hold-one.sh WHAT=ref`, log line that the reference and its u are final, our one-reaction hold-out **once** (`scored_runs.py --run one-reaction:holdout`), `WHAT=score`.
4. Reference at 0.5 s: `acc-gri2.sh`, record, orch, #226, #265. Then `Q=grib` (10-17) and `Q=gri2`; u rules for the hold-out are in ADR-0010; our GRI hold-out once, last.
5. Timing, lightly tuned OpenFOAM, measured next to projected. Then A-079, A-080, A-081.

## Know
- **host6: package 1 only.** Everything beside the reference stops if another user needs package 1. In the timing campaign nothing runs beside a timed run.
- host6's disk: 19 GB free. Nothing is deleted there (Aniruddh, 16 Dec). Scripts stop at 12 GB.
- **lab-2: left alone until Aniruddh says something.** d1, lab-3 and lab-4 are stopped by their board sensors; only Aniruddh clears that.
- `holdout/start-stopped-29dec` is a broken-off step 0: it shows nothing. `holdout/reh*` and `speed-test*` are tests at 0.1 m/s.
- `G4-lin-co02` (GRI, maxCo 0.2) had an unstable start: shown, never used.
