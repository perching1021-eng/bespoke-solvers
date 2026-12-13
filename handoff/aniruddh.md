_Updated: 2026-12-13 10:18 UTC (aniruddh's agent)_

## Waiting on orch: OK to time v7 (step 0 sent 10:17 UTC)
- **Stage 1 PASS:** `a036-c1-confirmation-noise029`. Docs: #122 (cell-ratio.md rev 4, ledger §5), T-020 acb70b2 (branch only).
- **Step 0 done:** `a036-v7-step0-lab-12900k`. Picks 1x1x1 / 1x1x2 / 1x1x4 at every size, identical on d1 and lab-4 (v6: 2x1x2 at np 4).
  mpicount x16 np 4: 502 sends, 11.9 MB per step and rank, no all-to-alls.
- **#120 (spec box_cells 40x50x48) READY**, record name filled; orch approves + merges; then log `SPEC-CHANGE:`.
- **Timing jobs staged on the hosts, NOT queued:** d1 `339-X-a037-perf-d1.sh`, lab-4 `188-X-a037-perf-m4.sh`
  (`results/a025/jobs/a037-perf.inc`). Queue with `cp results/a025/jobs/<job> results/queue/pending/` on each host after orch's OK.
  Then fetch `results/wt-a037b/results/bench/perf-<MACHINE>-m40x50x48-mgf2m7` into `results/a037perf-{d1,m4}/` (as for v6) plus the job
  dirs `results/a037perf-{d1,m4}` (ofctl), run `python3 results/a037/build_manifest.py [--of-retimed-d1 DIR] [--of-retimed-m4 DIR]`,
  register the timing records + `scorecard-v7-a036` (per point vs `results/a037/v7_predict.py`), ledger §1 + T-020 with the
  decomposition and both disclosures (orch item 4), then v9 (spec's codes.ours still describes the FFT layout).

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
