_Updated: 2026-12-29 19:54 UTC_

## Now (29 Dec, 19:54 UTC)
- **The solver is FROZEN at 08a2fbcc** (orch, 19:15 UTC). Nothing under `solvers/counterflow2d` changes on main until the scorecards are done. #258, #259, #261, #262 merged.
- **Scored accuracy runs done**, record `scored-accuracy-08a2fbcc`. Never repeat them; `--again` only after the log line went to orch.
  - GRI: all scored entries at 0.1 s pass; 0.2, 0.3, 0.5 s wait for the reference.
  - **One reaction: NOT CLAIMABLE**, three misses: flame position at 0.1 s; peak T at 0.1 s on 800x320; mass error larger on 800x320 than on 400x160. With Aniruddh through orch. Rules and solver stay as they are until he answers.
- **#226 (ADR-0010, draft):** hold-out rules are in, element gate is in. Open: GRI reference section, species counts with TDAC on 200x80 and with the 400x160 reference.
- **#244 (timing, draft):** cost of the 1-rank TDAC point written down; orch takes it to Aniruddh. Change nothing in ADR-0010 or the scorer for it until orch writes. Load-log filter check on 2 to 3 days of data still to do.

## Order agreed with orch
Main GRI reference to 0.5 s, one-reaction hold-out (about 6 h; asked whether still wanted), GRI hold-out (about 3 days), then timing (4 to 5 days). Nothing at 0.2 m/s has been run yet by either code.

## Machines
- **host6: package 1 only** (CPUs 10-19, 30-39); package 0 overheats. No sudo, no negative nice. If another user computes on package 1: accuracy runs to nice 19, tell orch.
- d1, lab-3 and lab-4 are stopped by their board sensors; only Aniruddh clears that. lab-2 is busy with others.

## Running
- host6, CPUs 10-17: GRI reference 400x160 `G4-lin-co005-co01`, to 0.2 s (about 23 UTC). Then the detached job `refgo` continues it to 0.5 s as `G4-lin-co005-co01-b` (about 21 h).
- host6, CPUs 18, 19, 38, 39: TDAC as shipped on 200x80 (`o023sp/tdac200`), then the job `ofnative` builds OpenFOAM with `-O3 -march=native` as a separate platform.
- host6: load logger, until the campaign is over. Summary due from 31 Dec.
- lab-2 job 661: second GRI run 0.1 to 0.2 s, paused while others use the machine.

## Next
1. At 0.2 s: asymmetry (limit 1 K, tell orch before scoring), u (limit b/4, OH and CO too), our errors with `results/ops/acc-gri.sh` on aniruddh's laptop. Same at 0.3 and 0.5 s.
2. Hold-out: `results/ops/hold0.sh` (step 0; rehearsed at 0.1 m/s), then the runs of ADR-0010. If step 0 gives maxCo 0.05, tell orch before the long run.
3. Timing, lightly tuned OpenFOAM, measured times next to the projection. Then A-079, A-080 on branches.

## Know
- In `o023sp/` on host6, `gri100` and `tdac100` are OpenFOAM's tutorials, not our solver.
- On 400x160 our own state at 0.1 s depends on the exact time steps by about 2e-3.
