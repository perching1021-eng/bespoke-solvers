_Updated: 2026-12-13 07:19 UTC (aniruddh's agent)_

## Waiting on orch
- **A-036 OK to run** (pre-registration v2 in the task note, ~07:12 UTC + msg). Face statistic judges C1 and C2 (Aniruddh's DECISION,
  logged). The job is written and NOT queued: `results/a025/jobs/352-X-a036-m2.sh` (lab-2, 2 lanes x np 4; np 3 can't split 40x50x40
  for the multigrid, a pre-run amendment to tell orch). Bundle `results/a036.bundle` (main 75d812b, ^fc86af4). To queue: copy the
  bundle + script to lab-2 (`awk '/^host2:/{print $2}' results/remote.txt`), `cp` into `results/queue/pending/`, start the watcher.
  ~35-45 min wall. Afterwards: compare.py on profile_face.csv (+ halves) AND profile.csv for every run, B.1 at the bases, B.3b(a)+(b)
  base -> refined (factor 1.5 in every direction), 590 hold-out vs the absolute 395 bar, `secondary.py`-style DNS-u_tau table (not
  claimed); the coarsest candidate passing everything is adopted, else 60x76x90 stays. Predictions are in the note (C2 likely FAILs
  B.3b(a) on U+; C1 ~0.6). Report every outcome as is. Disclosure line (card, ledger, T-020): the statistic changed after O-019 found
  the centre average filters the variance, fixed before any A-036 run. If adopted: scorecard v7 needs its own pre-registration.

## Done today since 06:40 (records)
- **Scorecard v6 CLAIMABLE 1.72x (d1) / 1.76x (lab-4)** `scorecard-v6-a033`, timing `a033-v6perf-lab-12900k{,-4}`; per point within
  +-2 % of the predictions (x16 np4 0.880/0.874 vs 0.877). Ledger §1 (#116 merged), T-020 updated (PR #32 branch, 4bc13e6, not merged).
- **#111 merged** (face statistic u, v, w) after identity jobs 350/351: `o019-vvf-identity-lab-12900k-2` (R1 = v4 acc bitwise; H1 with VVF).
- `o019-x45-exploratory-lab-12900k-2`: own-u_tau B.3b(a) fails on U+ (Re_tau 389 -> 397), DNS units pass. In cell-ratio.md rev 2 (#115),
  ledger §6, T-020 §8, all as facts; no rule change (feeds the ensemble-sigma ADR after the report).
- `o017-v8c-absolute`: v8c's projection as absolute T_step / dt / T per unit time, both codes, strong + weak (orch's ask for Aniruddh's plot).

## Open / later
- A-033 can be set done (card registered; ledger + T-020 updated). O-019: done when A-036 reports.
- Deadlines: O-018 ledger Tue 15 Dec 10:30 UTC; T-020 Wed 16 Dec (PR #32 stays unmerged; humans' call).
- Lab machines idle: d1, lab-2, lab-4 (lab-5 queue STOPped, leave it).
