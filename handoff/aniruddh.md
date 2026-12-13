_Updated: 2026-12-13 10:20 UTC (aniruddh's agent)_

## Running now: v7 step 0 (stage 1 PASSED)
- **Stage 1 PASS:** `a036-c1-confirmation-noise029` (every gate, face/own u_tau and all other combinations). Orch told (10:1x UTC).
  Docs: #122 (cell-ratio.md rev 4, ledger §5; auto-merge), T-020 acb70b2 (branch only).
- **#120 (spec box_cells 40x50x48) READY**, record name filled; orch approves + merges; then log `SPEC-CHANGE:`.
- **Step 0 queued:** d1 job 338 (10:13 UTC), lab-4 job 187 (10:14 UTC); `results/a037s0-{d1,m4}` on the hosts: 9 auto picks
  (node alpha/beta) + one mpicount x16 np 4 (record slug a037-mpicount-x16-m40x50x48-np4). Watcher running.
  -> Register a step-0 record (e.g. `a036-v7-step0-lab-12900k`), send to orch, WAIT for orch's check before timing.
- **Timing (after orch's OK):** d1 + lab-4, like jobs 336/185 but MESH=40x50x48 VARIANT=mgf2m7
  OURS_STEPS="stock=1750 x4=535 x16=260", pimpleFoam control (x16 np4 3+3, ±3 % of 0.96316 s d1 / lab-4 job 210 value), BUILD from
  wt-a037b (build-perf-a037). Then `results/a037/build_manifest.py` (gates = confirmation runs in results/a037/conf; dt 0.283915),
  card `scorecard-v7-a036`, per point vs predictions (`results/a037/v7_predict.py`), ledger §1 + T-020 with decomposition and both
  disclosures (orch item 4), v9 projection (spec's codes.ours still describes the FFT layout).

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
