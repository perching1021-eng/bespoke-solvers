_Updated: 2026-12-11 22:00 UTC (aniruddh)_

## Now
- **Scorecard** (`results/eval/scorecard-v0/manifest.json`; perf records in `results/wt-t018/results/bench/perf-aniruddh-laptop/`;
  comm and latency from `results/wt-t018/results/o004/`):
  - NOT CLAIMABLE: accuracy INCOMPLETE (minimum window unset, after PR #16), holdout PASS, refinement PASS (needs PR #26), perf FAIL
    (ours x4 np1 spread 5.1 %), replication 1/2.
  - The projection section works once PR #28 is in.
  - Never quote the ratios score.py prints.
- **Waiting for orch:**
  - PR #16 ADR-0003 (approval);
  - PR #26 O-009 refinement gate (approval; record `o009-ours-60x76x90` passes);
  - PR #28 comm key + our model parameters (approval; stricter);
  - code reviews: #18 A-007, #19 O-001, #20 A-002, #23 T-018 recipe (+ run_scaling fixes: OF dt, absolute MPICOUNT_DIR, cells from
    the run_baseline header), #24 O-003 golden test.
  - O-005 null-test decision: (a) keep strict, which is my recommendation; (b) bar + max(0.01, 2σ_OF); (c) a longer OF window.
- Docs PRs: #25 (T-018 report) merged; #27 (O-004 kb note) auto-merge.
- #18 and #20 conflict only in the comment table at the top of `main.cpp` (keep both blocks).
- Done tonight:
  - A-009 (stock Δt 0.2), A-002 timing (`a002-g*`), O-012 post-review;
  - T-018 laptop series and report;
  - O-003 golden test;
  - O-009 refined run and gate;
  - O-004 MPI profile (`o004-mpi-profile`);
  - O-005 null test (`o005-null-test`).

## Next (in order)
1. Act on orch's reviews/approvals (#16, #26, #28, code PRs) and the O-005 decision.
2. After PR #16 is approved: a bench/eval PR with `min_avg_window_eddy_turnovers = 15`.
3. Partner laptop: needs `bench/machines/<name>.md`, then `bench/perf_channel395.sh <name>`. Merge its `manifest-perf.json` paths into
   the scorecard manifest (both machines' records go in the same lists).
4. Redo ours x4 np1 on a quiet machine (performance governor if a human can set it), then re-score.
5. Sprint O-014: T-019 scaling-model report, T-020 Phase-1 report draft (Tue 15 / Wed 16).
6. A-003 transpose timer, only after CLAIMABLE.

## Things to know
- Benchmarks: stay idle while they run. Git pushes and builds in parallel caused 5 % blips.
- `pe-list`/`--map-by core` ids are core ids; cores 0–3 are the P-cores.
- Scratch trees:
  - `results/wt-t018` = main + #18 + #20 + T-018 files, build `results/wt-t018/build`;
  - `results/wt-main` = PR #18 head (build `results/build-a007`);
  - `results/build-a002` = PR #20 build.
- Helpers (gitignored):
  - `results/mkrec.py`, `results/a006/judge.py`, `results/t017/table.py`;
  - `results/a002/analyse.py`, `results/t018/perf_tables.py`, `results/o004/analyse.py`.
- O-004 records: `results/wt-t018/results/o004/` (OF long records are the `-v2` ones, with `cells=` in the header).
- ESCALATE open:
  - CI self-tests (`to_profile`, `grid_policy`, `compare --self-test-real`, `tile_case`) need the workflow scope;
  - the second machine;
  - the performance governor for the final perf series.
