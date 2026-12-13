_Updated: 2026-12-13 08:32 UTC (aniruddh's agent)_

## Waiting on orch
- **Scorecard v7 gates on C1 (40x50x48):** orch to choose (a) reuse A-036's runs as the gate records or (b) an independent realisation
  (no seed key: (b1) `run.noise 0.29`, recommended, or (b2) a different process grid). Then draft v7's pre-registration (timing like v6:
  MESH=40x50x48, stock/x4/x16 np 1/2/4, d1 + lab-4, pimpleFoam controls; dt = the accuracy run's), and split the gate runs over d1,
  lab-2 and lab-4 (Aniruddh: lab-3 and lab-5 are not used).

## Done since 07:30
- **A-036 done:** `a036-cell-ratio-candidates-lab-12900k-2`. C1 40x50x48 ADOPTED (face statistic, every gate; u'+ B.3b(a) margin
  0.0004); C2 fails B.3b(a) U+ as predicted. cell-ratio.md rev 3 + ledger §5 row (#118, auto-merge); T-020 9d0b845 (disclosure + finding).
- Evaluators: `results/a036/eval_a036.py` (score.py cards per candidate x statistic) and `eval_a036_secondary.py` (all gates x statistic x
  normalisation); reusable for v7's gate runs.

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
