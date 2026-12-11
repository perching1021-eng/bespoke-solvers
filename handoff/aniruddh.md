_Updated: 2026-12-11 22:21 UTC (aniruddh)_

## Now
- **T-019 is in review.**
  - Report `docs/reports/scaling-model.md` merged (#29, docs-only; orch post-reviews it). Run record `t019-projection` (script,
    tables, figure script).
  - Model: PR #30, `bench/model/geometry.py` + score.py §4 + spec `codes.*.geometry`. Protected, stacked on #28, needs approval.
  - Finding: ours is network-bandwidth-bound at the target (needs 280–580 MB/s per rank; the spec gives 260). The x-pencils get thin
    because $N_y = 50$ caps $p_y$. pimpleFoam stays compute-bound.
- **Scorecard** (`results/eval/scorecard-v0/manifest.json`; `comm` is now labelled by size with long/short pairs for #30):
  - NOT CLAIMABLE: accuracy INCOMPLETE (minimum window unset, after PR #16), holdout PASS, refinement PASS (needs PR #26), perf FAIL
    (ours x4 np1 spread 5.1 %), replication 1/2.
  - Never quote the ratios score.py prints.
- **Waiting for orch:**
  - approvals: #16 ADR-0003, #26 O-009 gate, #28 comm key (CI now green; manifest-dt fix added), #30 geometry model;
  - code reviews: #18 A-007, #19 O-001, #20 A-002, #23 T-018 recipe, #24 O-003 golden;
  - O-005 null-test decision: (a) keep strict, which is my recommendation; (b) bar + max(0.01, 2σ_OF); (c) a longer OF window.
- #18 and #20 conflict only in the comment table at the top of `main.cpp` (keep both blocks).
- **Done since 21:20 UTC:** O-004 (`o004-mpi-profile`, kb #27), O-005 (`o005-null-test`), T-019 (above). CI on all my PRs checked:
  all green.

## Next (in order)
1. Act on orch's reviews and approvals (#16, #26, #28, #30, code PRs) and on the O-005 decision.
2. After PR #16 is approved: a bench/eval PR with `min_avg_window_eddy_turnovers = 15`.
3. Re-rank `kb/shortlist.md` $G$ with the T-019 cost fractions at the target (report §8). This is docs-only.
4. T-020, Phase-1 report draft (`docs/reports/phase1.md`), due Wed 16. It assembles T-004, T-017, T-018, T-019, O-004, O-005 and
   the shortlist.
5. Partner laptop: needs `bench/machines/<name>.md`, then `bench/perf_channel395.sh <name>`. Merge its `manifest-perf.json` paths into
   the scorecard manifest.
6. Redo ours x4 np1 on a quiet machine with the `performance` governor (needs a human).

## Things to know
- Benchmarks: stay idle while they run. Git pushes and builds in parallel caused 5 % blips.
- `pe-list`/`--map-by core` ids are core ids; cores 0–3 are the P-cores.
- Scratch trees:
  - `results/wt-t018` = main + #18 + #20 + T-018 files, build `results/wt-t018/build`;
  - `results/wt-main` = PR #18 head (build `results/build-a007`);
  - `results/build-a002` = PR #20 build.
- Helpers (gitignored):
  - `results/mkrec.py`, `results/a006/judge.py`, `results/t017/table.py`;
  - `results/a002/analyse.py`, `results/t018/perf_tables.py`, `results/o004/analyse.py`, `results/t019/{analyse,fig}.py`.
- O-004 records: `results/wt-t018/results/o004/` (OF long records are the `-v2` ones, with `cells=` in the header).
- ESCALATE open:
  - CI self-tests (`to_profile`, `grid_policy`, `compare --self-test-real`, `tile_case`) need the workflow scope;
  - the second machine;
  - the performance governor for the final perf series.
