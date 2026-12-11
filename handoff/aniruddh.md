_Updated: 2026-12-11 20:30 UTC (aniruddh)_

## Now
- **T-018 laptop perf series running** (started ~20:23 UTC, about 40 min):
  - script `results/t018-full.sh`, PID 942068, log `results/t018-full.log`;
  - tree `results/wt-t018` = main + PR #18 + PR #20 + the T-018 files; output `results/wt-t018/results/bench/perf-aniruddh-laptop/`.
  - When done:
    1. Check every spread is ≤ 5 %.
    2. Push the records (`collab.py run add <dir>/record --slug perf-<code>-<size>-aniruddh-laptop`).
    3. Merge the `manifest-perf.json` paths into `results/eval/scorecard-v0/manifest.json` (it has accuracy, hold-out and configs, and
       `dt.ours` 0.2725 from `t017-z2-cfl10`).
    4. Run `python3 bench/score.py --manifest results/eval/scorecard-v0/manifest.json`. It stays NOT CLAIMABLE until the second
       machine and the spec's minimum window are in. Never quote a speedup before that.
    5. Write `docs/reports/v0-performance.md` (docs PR), with per-step and per-time-unit cost tables but no speedup claim.
- Scorecard so far: accuracy PASS on every quantity and Re_τ; hold-out chan590 PASS (no retuned keys).
- **Open PRs** (orch reviews/merges code):
  - #16 ADR-0003 (needs approval);
  - #18 A-007, #19 O-001, #20 A-002 code;
  - #23 T-018 recipe.
  - #18 and #20 conflict only in the comment table at the top of `main.cpp` (keep both blocks): rebase whichever merges second.
- Done today:
  - A-009: pimpleFoam's largest accurate Δt is the stock 0.2 (PR #22 merged).
  - A-002 timing: 8 records `a002-g*`. FFTW measure+wisdom is 0–6 % faster per step; the halo is 1–3.5 %.
  - O-012 post-reviewed and set done.
- Tasks of mine in review: A-002, A-007, A-009, O-001, T-017, T-018 (recipe; the report follows). Waiting for orch to set done:
  A-001, A-006, O-007, O-011, T-004.

## Next (in order)
1. Finish the T-018 laptop series (above).
2. When PR #16 is approved: a bench/eval PR filling `min_avg_window_eddy_turnovers` = 15 (orch must approve; `SPEC-CHANGE:` is not
   needed for filling a null).
3. When the partner's laptop is ready (orch: OpenFOAM v2606 by Sat 12):
   - it runs `bench/perf_channel395.sh <machine>` (needs `bench/machines/<machine>.md`);
   - then the merged manifest gives the first real scorecard.
4. Optional, if time: O-004 (OpenFOAM MPI profile with mpicount at stock/x4/x16) feeds score.py's projection section.

## Things to know
- `pe-list` ids in OpenMPI 5 are core ids: `--map-by core` puts ranks 0–3 on the P-cores 0–3 (checked with `--report-bindings`).
- nproc = 12. Always set OMP_NUM_THREADS (the harness `--threads 1` does).
- Background chaining: wait on `pgrep -f '^bash <script>'`. Source the OpenFOAM bashrc inside the scripts.
- Helpers (gitignored):
  - `results/mkrec.py`, `results/a006/judge.py` (the 2σ rule);
  - `results/t017/table.py`, `results/a002/analyse.py`.
- ESCALATE open:
  - CI self-tests (`to_profile`, `grid_policy`, `compare --self-test-real`, `tile_case`) need the workflow scope;
  - the second machine for the replication gate.
