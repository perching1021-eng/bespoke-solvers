_Updated: 2026-12-30 00:12 UTC_

## Now (30 Dec, 00:15 UTC)
- **The solver is FROZEN at 08a2fbcc** (orch, 29 Dec 19:15 UTC). Nothing under `solvers/counterflow2d` that changes a result or a time goes to main until the scorecards are done.
- **Scored accuracy runs done**, record `scored-accuracy-08a2fbcc`. Never repeat them; `--again` only after the log line went to orch.
  - GRI: all scored entries at 0.1 s pass. 0.2 s: evaluated, u not settled (needs the second fine run). 0.3 and 0.5 s wait for the reference.
  - **One reaction: NOT CLAIMABLE**, three misses. It is still timed, without a speed-up.
- **u with GRI (orch, 29 Dec 23:00 UTC):** step part from 0.2 s on = 400x160 pair at 0.2 s + 200x80 pair, in full, and the start must fade. In ADR-0010, `accuracy.py --ref-start` and the scorer (#226).

## Pull requests
- #226 (ADR-0010, draft): open is the GRI reference section only.
- #244 (timing, draft): approved by orch; binding once the filter's limits are checked against 2 to 3 days of load log and orch has written so.
- #265 (report, draft): open are GRI from 0.2 s on, hold-out, timing.
- #266 (harness may run the native OpenFOAM build): waits for orch's review.

## Running (all host6, nice 19)
- CPUs 10-17, job `refgo`: GRI reference 0.2 to 0.5 s, `G4-lin-co005-co01-b`. 0.3 s about 09:00 UTC, 0.5 s about midnight.
- CPUs 30-37, job `ref2`: second run 0.1 to 0.2 s, `G4-lin-co01-cont2`, until about 08:00 UTC.
- CPUs 18, 19, 38, 39, job `holdone`: one-reaction hold-out at 0.2 m/s, OpenFOAM only, maxCo up to 0.05, in `holdout/ref`. About 6 h.
- Load logger. Summary due from 31 Dec.
- lab-2 job 661 (mine, paused) is the same as `ref2`; withdraw it when `ref2` has ended.

## Next, all agreed with orch
1. `ref2` ends: `results/ops/acc-gri2.sh` on aniruddh's laptop (all twelve entries, old run shown). **Has the start faded?** If not, the second run goes on to 0.3 s first. Record, table to orch, #226, #265.
2. If it has faded: step 0 of the hold-out on CPUs 30-37 (`hold0.sh`, `SEQ=30-37 SEQN=8`), about 12 h beside the reference. maxCo 0.05 or nothing: stop, tell orch.
3. `hold1.sh Q=one2` (the two one-reaction runs with 0.1), then our one-reaction hold-out **once** (`scored_runs.py --run one-reaction:holdout`). Asymmetry of each 400x160 run as soon as it has a gated time.
4. Reference at 0.5 s: evaluate, then `hold1.sh Q=gri` and `Q=gri2` (about 45 h), then our GRI hold-out once.
5. Timing, lightly tuned OpenFOAM, measured next to projected. Then A-079, A-080, A-081.

## Know
- **host6: package 1 only.** Everything beside the reference stops if another user needs package 1. In the timing campaign nothing runs beside a timed run.
- host6's disk is 98 % full (24 GB free). Nothing is deleted there (Aniruddh, 16 Dec). Scripts stop at 12 GB.
- `holdout/start-stopped-29dec` is a broken-off step 0: it shows nothing. `holdout/reh*` and `speed-test*` are tests at 0.1 m/s.
- d1, lab-3 and lab-4 are stopped by their board sensors; only Aniruddh clears that. lab-2 is busy with others.
- `G4-lin-co02` (GRI, maxCo 0.2) had an unstable start: shown, never used.
