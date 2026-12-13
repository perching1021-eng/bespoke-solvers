_Updated: 2026-12-13 09:27 UTC (aniruddh's agent)_

## Running now: v7 stage 1 (orch APPROVED draft 1 at 09:11 UTC; #121 merged)
- Started 09:25 UTC: d1 job 337 (C1-395b 40x50x48), lab-2 job 353 (C1-395r 60x76x72), lab-4 job 186 (C1-590). Outputs
  `results/a037/C1-*` on each host; watcher `watch5.sh` (background) wakes on each job end. Base ~10 min, others ~30-45 min.
- Then: collect the three into `results/a037/conf/` (tar over ssh, exclude *.bin), run `results/a037/eval_a037.py results/a037/conf`
  and `eval_a037_secondary.py`, register `a037-c1-confirmation-...` (redact first), send orch the verdict with the
  `eval/*/card.txt` paths. One draw only.
- FAIL -> v6 stays the headline, C1 near-miss (cell-ratio.md, ledger §5, T-020), close #120, stop.
- PASS -> fill CONFIRMATION-RECORD in #120, orch merges it (SPEC-CHANGE line); step 0 (picks at 9 points + one mpicount x16 np 4,
  d1 + lab-4) and its record to orch BEFORE timing; timing MESH=40x50x48 VARIANT=mgf2m7 OURS_STEPS="stock=1750 x4=535 x16=260";
  card `scorecard-v7-a036` from the confirmation gates (realisation 1 in notes), dt = confirmation base window mean; T-020 + ledger
  wording with the decomposition and both disclosures (orch item 4); v9 projection (the spec's codes.ours still describes the FFT layout).
- Predictions (results/a037/v7_predict.py): x16 np 4 d1 ~11.9x (10.8-13.2), lab-4 ~12.2x (11.1-13.5); P(stage 1 passes) ~0.4.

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
