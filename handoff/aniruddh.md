_Updated: 2026-12-29 22:42 UTC_

## Now (29 Dec, 22:45 UTC)
- **The solver is FROZEN at 08a2fbcc** (orch, 19:15 UTC). Nothing under `solvers/counterflow2d` that changes a result or a time goes to main until the scorecards are done.
- **Scored accuracy runs done**, record `scored-accuracy-08a2fbcc`. Never repeat them; `--again` only after the log line went to orch.
  - GRI: all scored entries at 0.1 s pass. **0.2 s: evaluated, not settled.** Asymmetry 5e-5 K. Our errors are far below the bars, but the step part of u needs a second fine run. Full numbers in the message to orch of 22:36 UTC; not in a run record yet.
  - **One reaction: NOT CLAIMABLE**, three misses: flame position at 0.1 s; peak T at 0.1 s on 800x320; mass error larger on 800x320 than on 400x160. They stand, no new freeze, unless Aniruddh decides otherwise.
- **#226 (ADR-0010, draft):** open: GRI reference section, species counts with TDAC on 200x80 and with the 400x160 reference.
- **#244 (timing, draft):** three runs of TDAC at 1 rank stay (campaign about 63 h). Open: load-log filter check on 2 to 3 days of data.
- **#265 (report, draft):** accuracy so far. Open: 0.2 s and later, both OpenFOAM columns, hold-out, timing.

## Order agreed with orch
GRI reference to 0.5 s, GRI hold-out (step 0 first) with the one-reaction hold-out beside it, then timing. Nothing at 0.2 m/s has been run yet by either code.

## Machines
- **host6: package 1 only** (CPUs 10-19, 30-39); package 0 overheats. No sudo, no negative nice. If another user computes on package 1: accuracy runs to nice 19, tell orch.
- **host6's disk is 98 % full** (25 GB free). Raw output is neither deleted nor copied; if it gets low, Aniruddh asks the admin.
- d1, lab-3 and lab-4 are stopped by their board sensors; only Aniruddh clears that. lab-2 is busy with others.

## Running (all host6, nice 19)
- CPUs 10-17: job `refgo`, GRI reference 400x160 from 0.2 to 0.5 s, `G4-lin-co005-co01-b`.
- CPUs 30-37: job `ref2`, second run 0.1 to 0.2 s, `G4-lin-co01-cont2`, for the step part of u. Started 22:33 UTC, about 8 to 10 h.
- CPUs 18, 19, 38, 39: job `ofnative2`, OpenFOAM built with `-O3 -march=native` as a separate platform.
- Load logger, until the campaign is over. Summary due from 31 Dec.
- lab-2 job 661 is the same calculation as `ref2`, paused; withdraw it when `ref2` is finished.

## Next
1. When `ref2` is at 0.2 s: `results/ops/eval02.sh` with that pair, record, then #226 and #265. orch was asked how to form the step part at 0.3 and 0.5 s.
2. At 0.3 and 0.5 s: asymmetry (limit 1 K, tell orch before scoring), u, our errors.
3. Hold-out: `results/ops/hold0.sh` (step 0; rehearsed at 0.1 m/s), then the runs of ADR-0010. If step 0 gives maxCo 0.05, tell orch before the long run.
4. Timing, lightly tuned OpenFOAM, measured times next to the projection. Then A-079, A-080, A-081.

## Know
- In `o023sp/` on host6, `gri100` and `tdac100` are OpenFOAM's tutorials, not our solver.
- On 400x160 our own state at 0.1 s depends on the exact time steps by about 2e-3.
- The old GRI run with maxCo 0.2 (`G4-lin-co02`) had an unstable start and does not agree at 0.2 s: do not use it as a reference there.
