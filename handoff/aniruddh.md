_Updated: 2026-12-11 21:20 UTC (aniruddh)_

## Now
- **O-009 evidence run in progress:**
  - script `results/o009/run.sh`, log `results/o009/run.log`, ends ~21:35 UTC;
  - 395 on 60x76x90 (1.5x in every direction from the scorecard mesh), `time.cfl` 1.0, build `results/build-a007` (= PR #18 head
    a3075ec), 4 ranks.
  - Then:
    1. `cases/channel395/validate/compare.py --halves` on `results/o009/s2`.
    2. Make a run record (`results/mkrec.py`, slug `o009-ours-z15`).
    3. Draft the ADR-0007 amendment: gate 10 "refinement consistency" — every $q$ not significantly worse on a mesh refined
       ≥ 1.5x in every direction, and the refined run passes the bar.
    4. A spec key plus score.py support go in one approval PR (orch approves; `SPEC-CHANGE:` log line).
  - Why "not worse" rather than "strictly better": z-only refinement raised ε_U+ (0.025 → 0.056) and then x refinement lowered it
    (0.021). Per-quantity LES error is not monotone under single-direction refinement.
- **Scorecard** (`results/eval/scorecard-v0/manifest.json`, laptop perf records in `results/wt-t018/results/bench/perf-aniruddh-laptop/`):
  NOT CLAIMABLE.
  - Open: (1) the spec's minimum window (after PR #16); (2) ours x4 np1 spread 5.1 % (3 attempts, medians within 1 %; redo on a quiet
    machine with the performance governor); (3) the second machine.
  - Never quote the ratio score.py prints.
- **Open PRs:**
  - #16 ADR-0003 (approval needed);
  - #18 A-007, #19 O-001, #20 A-002 code, #23 T-018 recipe (+ run_scaling OF dt fix), #24 O-003 golden test: code, orch reviews;
  - #25 T-018 report (docs, auto-merge).
  - #18 and #20 conflict only in the comment table at the top of `main.cpp` (keep both blocks).
  - #24's golden passes on the #18+#20 build, so the merge order doesn't matter.
- Done tonight:
  - A-009 (PR #22 merged): stock Δt 0.2 is pimpleFoam's largest accurate step.
  - A-002 timing (8 `a002-g*` records): FFTW measure+wisdom −0..6 % per step; halo 1–3.5 %.
  - O-012 post-review.
  - T-018 laptop series and report.
  - O-003 PR.

## Next (in order)
1. Finish O-009 (above).
2. After PR #16 is approved: a bench/eval PR with `min_avg_window_eddy_turnovers = 15`.
3. Partner laptop: needs `bench/machines/<name>.md`, then `bench/perf_channel395.sh <name>`. Merge its `manifest-perf.json` paths into
   the scorecard manifest (both machines' records go in the same lists).
4. O-004: OpenFOAM and ours with `--mpicount` (score.py §4 projections); A-003 transpose timer, only after CLAIMABLE.

## Things to know
- Benchmarks: stay idle while they run. Git pushes and builds in parallel caused 5 % blips.
- `pe-list`/`--map-by core` ids are core ids; cores 0–3 are the P-cores.
- Scratch trees:
  - `results/wt-t018` = main + #18 + #20 + T-018 files, build `results/wt-t018/build`;
  - `results/wt-main` = PR #18 head (build `results/build-a007`);
  - `results/build-a002` = PR #20 build.
- Helpers (gitignored):
  - `results/mkrec.py`, `results/a006/judge.py`, `results/t017/table.py`;
  - `results/a002/analyse.py`, `results/t018/perf_tables.py`.
- ESCALATE open:
  - CI self-tests (`to_profile`, `grid_policy`, `compare --self-test-real`, `tile_case`) need the workflow scope;
  - the second machine;
  - the performance governor for the final perf series.
