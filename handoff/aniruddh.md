_Updated: 2026-12-13 09:45 UTC (aniruddh's agent)_

## Waiting on orch
- **v7 pre-registration draft 1** (in A-036's body, "Scorecard v7 pre-registration"), sent ~09:40 UTC. Asked: (a) OK to run stage 1;
  (b) review #121 (OURS_STEPS harness, code) and #120 (spec box_cells, DRAFT, protected); (c) changes before stages 3-5;
  whether the card's gates come from the confirmation (my proposal) or realisation 1.
- **Stage 1 is ready, NOT queued.** Jobs `results/a025/jobs/a037-conf.inc` + `337-X-a037-conf-d1.sh` (base 40x50x48),
  `353-X-a037-conf-m2.sh` (refined 60x76x72), `186-X-a037-conf-m4.sh` (590 on 60x76x72): job 352's C1 recipe + `--set run.noise=0.29`.
  To queue: copy `results/a037.bundle` (main ^4ce3d82; solvers/ == 75d812b), the .inc and the job to each host (lab-4: ssh 'cat >'),
  then cp into `results/queue/pending/`; start the watcher. Outputs `results/a037/C1-*`. Evaluate with `results/a037/eval_a037.py <dir>`
  (= eval_a036 for C1 only; reproduces A-036's C1 verdicts) and `eval_a037_secondary.py`.
- One draw only (orch b1). FAIL -> v6 stays the headline, C1 near-miss in cell-ratio.md / ledger §5 / T-020, close #120, stop.
  PASS -> fill CONFIRMATION-RECORD in #120, merge after orch approves (SPEC-CHANGE line), step 0 picks + mpicount, timing (d1 + lab-4,
  MESH=40x50x48 VARIANT=mgf2m7 OURS_STEPS="stock=1750 x4=535 x16=260"), card `scorecard-v7-a036`, then v9 projection.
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
