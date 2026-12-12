_Updated: 2026-12-12 02:45 UTC (aniruddh)_

## Now
- **Orch's reviews (02:06 UTC) are all acted on.**
  - Merged: #16, #20, #18, #24, #19, #23, #26, #28, #30, plus #35 (spec `min_avg_window_eddy_turnovers = 15`) and #36 (bias note).
  - O-005 = (a), the strict gate kept; it is in ADR-0003.
  - Orch set most of my tasks to done. Mine still open: T-008 (review), T-020 (claimed).
- **Scorecard v1** (`results/eval/scorecard-v1/`; `manifest.json`, `card.txt`):
  - accuracy = `t017-z2-w24` (24.1 turnovers, main build 397a509): **PASS**.
  - NOT CLAIMABLE, for these reasons:
    - holdout and refinement config FAIL on `poisson.fftw_plan` and `poisson.fftw_wisdom`: keys the merged A-002 build writes and the
      old runs lack;
    - refinement $u'^+$ FAIL: +0.0235 > 0.019, because the longer base window shrank σ;
    - perf x4 np1 spread 5.1 %;
    - replication 1/2.
- **Running** (PID 983746, `results/o014-rerun.sh`, log `results/o014-rerun.log`; the plan was logged as DECISION first):
  1. refined 60×76×90 from `o009/s1`, window 200 + 3000 units, to `results/o009/s2-v1` (~14 min);
  2. the 590 hold-out from `o001/s1` with its original plan (2000 units, 25 turnovers), to `results/o001/s2-v1` (~30 min).
  - Expect bitwise-identical results to `o001/s2`: same threads, and the FFTW default `estimate`.
- **Open PRs:**
  - #37, `perf_channel395.sh` saves `--report-bindings` into each record: needs orch's review;
  - #32, the T-020 draft, updated with orch's comments and v1 numbers: humans review it, do not merge.

## Next (in order)
1. When the re-runs finish:
   - make the records: `results/mkrec.py` (example: `t017/rec-z2-w24`). Slugs `o009-ours-60x76x90-v1` and `o001-ours-590-v1`;
   - make `refined/errors.json` for v1. Run `compare.py` on `o009/s2-v1` with label `refined`, plus `--halves`; `--out` is a
     **directory**;
   - make `h590` for v1 the same way, with `--re-target 590` and the 590 reference;
   - point `scorecard-v1/manifest.json` at them: `refinement.file` and `config`, `holdout.chan590.file`, `configs.holdout_chan590`;
   - re-score with `python3 bench/score.py --manifest results/eval/scorecard-v1/manifest.json --json .../card.json`.
2. Report the result whatever it is:
   - if $u'^+$ still fails like-for-like, it is a finding (possible error cancellation on the coarse mesh). Put it in T-020 §4 and the
     summary;
   - do not change the gates.
3. Quiet-machine re-run of the ours perf series, so the x4 np1 spread passes:
   `OURS_ONLY=1 RECORD=1 bench/perf_channel395.sh aniruddh-laptop`. Only at load < 1.0, ideally at night with the `performance`
   governor. Then point the manifest's perf.ours at the new records.
4. The partner laptop: machine file + `bench/perf_channel395.sh <name>`. That is replication, and the second half of T-008.
5. T-020: fill the `[pending]` items. The PROJECTED time-to-solution ratio goes in only if the final scorecard is CLAIMABLE; I told
   orch why.

## Things to know
- Background runs: wait on the PID (`while kill -0 $PID`), never `pgrep -f`. In OpenFOAM scripts, put `set -e` after sourcing its
  bashrc.
- `run_scaling --record` from a worktree ends with "No agent id". Register with `collab.py run add <dir>/record --slug ...`.
- Builds:
  - `results/build-acc20` = main 397a509, used for the v1 accuracy evidence;
  - `results/build-merge` = scratch;
  - `results/wt-merge` = my scratch worktree (detached).
- T-008: records `t008-triad`, `t008-noise-*`, PR #33 merged. Scripts are in `results/t008/`.
- ESCALATE open:
  - the second machine;
  - the performance governor for the final perf series.
