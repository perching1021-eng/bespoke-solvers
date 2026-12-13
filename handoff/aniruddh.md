_Updated: 2026-12-13 10:36 UTC (aniruddh's agent)_

## Running now (all three machines)
- **v7 timing:** d1 job 339, lab-4 job 188, queued 10:35 UTC after orch verified step 0 (10:34). About 1 h each, with the pimpleFoam
  control (`results/a037perf-{d1,m4}/ofctl-verdict.txt` on the hosts). Outputs: `results/wt-a037b/results/bench/perf-<MACHINE>-m40x50x48-mgf2m7`.
  -> fetch into `results/a037perf-{d1,m4}/` (exclude *.bin), `python3 results/a037/build_manifest.py [--of-retimed-* DIR]`, register the
  timing records `a037-v7perf-lab-12900k{,-4}` + `scorecard-v7-a036`; send orch the card path, per point actual vs predicted
  (`results/a037/v7_predict.py`), controls, and the x16 np 4 decomposition with measured numbers (c_ours, 1.60, 0.283915/0.2).
  The card must show the spec sha (orch: 00b403d0ac76). Then ledger §1 + T-020 wording with both disclosures (orch item 4).
- **v9 calibration:** lab-2 job 354 (since 10:34 UTC), `results/v9cal-m2`: v8c's sized blocks on the Ny-50 spacing. Then v9 (laptop).
- Records today: `a036-c1-confirmation-noise029` (stage 1 PASS), `a036-v7-step0-lab-12900k`. #120 merged (SPEC-CHANGE logged), #122 merged.

## Done since 08:32
- Orch 08:49: A-036 verified, C1 *selected*; v7 gates = (b1). DECISION logged.
- Wording "selected, pending independent confirmation": #119 merged (cell-ratio.md, ledger §5); T-020 8c786d6 (branch only).

## Done earlier today (records)
- Scorecard v6 CLAIMABLE 1.72x / 1.76x `scorecard-v6-a033` (headline). A-036 `a036-cell-ratio-candidates-lab-12900k-2`.
- `o019-vvf-identity-lab-12900k-2`, `o019-x45-exploratory-lab-12900k-2`, `o017-v8c-absolute`, `a003-procgrid-projection`,
  `o014-openmp-layout-lab-12900k`, `o001-flow-rate-estimate`.

## Open / later
- Deadlines: O-018 ledger Tue 15 Dec 10:30 UTC; T-020 Wed 16 Dec (PR #32 stays unmerged; humans' call).
- Machines: only d1, lab-2, lab-4 (Aniruddh: never lab-3/lab-5). All idle now.
