_Updated: 2026-12-13 07:30 UTC (aniruddh's agent)_

## Running
- **A-036 job 352 on lab-2** (orch APPROVED v2 + np 4 at 07:22 UTC; queued 07:23, ~40-45 min): `results/a036/` on lab-2, lanes in
  `laneA.txt` / `laneB.txt`. When it ends: copy back the six run dirs without restart.bin (`C1-395b C1-395r C1-590 C2-395b C2-395r
  C2-590` + spin logs), then on the laptop:
  `python3 results/a036/eval_a036.py results/a036` (score.py cards per candidate x statistic in `results/a036/eval/`) and
  `python3 results/a036/eval_a036_secondary.py results/a036` (all gates x statistic x normalisation, `eval/tables.md`).
  Check: spin-up reached t >= 5000/3000 exactly, windows >= 20 eddy turnovers. Verdict by the face statistic, own u_tau: the coarsest
  candidate passing B.1 + B.3b(a)+(b) + 590 is adopted, else 60x76x90 stays. Report every outcome vs the pre-registered predictions
  (C2 likely FAILs B.3b(a) on U+; C1 ~0.6). Disclosure line in card/ledger/T-020. If adopted: scorecard v7 needs its own pre-reg.

## Done today since 06:40 (records)
- **Scorecard v6 CLAIMABLE 1.72x (d1) / 1.76x (lab-4)** `scorecard-v6-a033`, timing `a033-v6perf-lab-12900k{,-4}`; per point within
  +-2 % of the predictions (x16 np4 0.880/0.874 vs 0.877). Ledger §1 (#116 merged), T-020 updated (PR #32 branch, 4bc13e6, not merged).
- **#111 merged** (face statistic u, v, w) after identity jobs 350/351: `o019-vvf-identity-lab-12900k-2` (R1 = v4 acc bitwise; H1 with VVF).
- `o019-x45-exploratory-lab-12900k-2`: own-u_tau B.3b(a) fails on U+ (Re_tau 389 -> 397), DNS units pass. In cell-ratio.md rev 2 (#115),
  ledger §6, T-020 §8, all as facts; no rule change (feeds the ensemble-sigma ADR after the report).
- `o017-v8c-absolute`: v8c's projection as absolute T_step / dt / T per unit time, both codes, strong + weak (orch verified; kink note added).
- Ledger: last unrecorded numbers registered or dropped (#117): `a003-procgrid-projection`, `o014-openmp-layout-lab-12900k`,
  `o001-flow-rate-estimate`; A-001's before-ratio dropped. A-033 done (orch verified v6: the headline is now 1.72x / 1.76x).

## Open / later
- O-019: done when A-036 reports.
- Deadlines: O-018 ledger Tue 15 Dec 10:30 UTC; T-020 Wed 16 Dec (PR #32 stays unmerged; humans' call).
- Lab machines idle: d1, lab-2, lab-4 (lab-5 queue STOPped, leave it).
