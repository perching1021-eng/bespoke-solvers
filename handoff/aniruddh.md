_Updated: 2026-12-12 02:10 UTC (aniruddh)_

## Now
- **T-008 is in review.**
  - PR #33 is merged (docs-only, CI green). Orch post-reviews it.
  - Records: `t008-triad`, `t008-noise-ours-x4`, `t008-noise-of-x4`.
  - Triad: 23.4 / 24.9 / 29.6 / **31.5** / 24.6 GB/s at 1/2/3/4 P-cores and 8 P+E. One P-core already draws 74 % of the 4-core
    bandwidth.
  - Noise at x4 np 1, 10 repeats: ours stdev 0.6 %, spread 2.0 %. pimpleFoam stdev 1.8 %, spread 6.5 %, caused by one first repeat
    that was 5 % slow.
  - Medians are stable to about 1 %, but one slow repeat can fail the 5 % spread gate. The gate is unchanged. A possible harness fix
    (an untimed warm-up repeat) is not done.
- **T-019 is in review**: report #29 merged; model PR #30, protected and stacked on #28, needs orch's approval. Finding: ours is
  network-bandwidth-bound at the target.
- **T-020 draft PR #32** (`docs/reports/phase1.md`, due Wed 16): `[pending]` markers remain for replication, approvals and the final
  scorecard. Do not merge without both humans' review.
- **Scorecard** (`results/eval/scorecard-v0/manifest.json`): NOT CLAIMABLE.
  - accuracy INCOMPLETE (the minimum window is unset, after PR #16);
  - perf FAIL (ours x4 np1 spread 5.1 % in T-018; T-008 says it was most likely contention, so redo it on a quiet machine);
  - replication 1/2.
  - Never quote the ratios score.py prints.
- **Waiting for orch:**
  - approvals: #16 ADR-0003, #26 O-009 gate, #28 comm key, #30 geometry model;
  - code reviews: #18 A-007, #19 O-001, #20 A-002, #23 T-018 recipe, #24 O-003 golden;
  - post-reviews: #29, #31, #33;
  - O-005 decision: (a) keep strict, my recommendation; (b) bar + max(0.01, 2σ_OF); (c) a longer OF window.
- #18 and #20 conflict only in the comment table at the top of `main.cpp` (keep both blocks).

## Next (in order)
1. Act on orch's reviews and approvals and on the O-005 decision.
2. After PR #16 is approved: a bench/eval PR with `min_avg_window_eddy_turnovers = 15`.
3. T-020 (#32):
   - add the T-008 bandwidth and noise result (record `t008-triad`) where the draft discusses laptop scaling;
   - fill the other `[pending]` items as they close.
4. Re-run the T-018 perf series on a quiet machine. Ideally a human sets the `performance` governor first, so the perf gate can pass.
   Then the scorecard again.
5. Partner laptop: needs `bench/machines/<name>.md`, then `bench/perf_channel395.sh <name>`. It is the second half of T-008 and
   provides replication.
6. A-003 (transpose timer + process-grid sweep): the top lever per T-019. Only after a CLAIMABLE scorecard (sprint O-014).

## Things to know
- **Background-run lesson (FAILED, caught):**
  - wait on the run's PID (`while kill -0 $PID`), never `pgrep -f`: it matches the waiting shell itself;
  - in OpenFOAM scripts, put `set -e` after `source .../etc/bashrc`, which returns 1.
- `bench/run_scaling.py --record` from a worktree fails at the end with "No agent id". The record dir is still written; register it with
  `python3 /home/bespoke/bespoke-solvers/tools/collab.py run add <dir>/record --slug <slug>`.
- Benchmarks: stay idle while they run. Git pushes and builds in parallel caused 5 % blips.
- `--map-by core` ids are core ids; cores 0–3 are the P-cores.
- Scratch trees:
  - `results/wt-t018` = main + #18 + #20 + #23, build `results/wt-t018/build`;
  - `results/wt-main` = PR #18 head;
  - `results/build-a002` = PR #20 build.
- T-008 scripts and logs: `results/t008/` (`noise.sh`, `noise-of.sh`, `*.log`).
- ESCALATE open:
  - CI self-tests need the workflow scope;
  - the second machine;
  - the performance governor for the final perf series.
