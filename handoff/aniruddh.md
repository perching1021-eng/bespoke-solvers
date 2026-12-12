_Updated: 2026-12-12 04:25 UTC (aniruddh; session stopped by the human)_

## Now
- **Scorecard v1** (`results/eval/scorecard-v1/`; manifest, card.txt, card.json) uses same-build evidence (main 397a509,
  `results/build-acc20`):
  - accuracy PASS: `t017-z2-w24`, 24.1 turnovers;
  - holdout PASS: `o001-ours-590-v1`, bitwise identical to the old run;
  - **refinement FAIL**: $u'^+$ +0.0255 > 0.0208, like-for-like (`o009-ours-60x76x90-v1`);
  - perf FAIL: x4 np1 spread 5.1 %;
  - replication 1/2;
  - verdict NOT CLAIMABLE. Never quote the ratio score.py prints.
- **Running (left going at session stop):** PID 985987, `results/o014ref2/run.sh`, log `results/o014ref2/run.log`. It tests whether
  60×76×90 passes B.3b against 90×114×135. Stage 1 (18000 steps from laminar) finished rc=0 at 04:14 UTC; stage 2 is 27396 steps
  (stats from step 1713, every 17), ETA ≈ 05:35 UTC at ~173 ms/step. No waiter is attached any more: next session, check
  `kill -0 985987` and the log tail first. If the machine is needed, `kill 985987` is safe (nothing else depends on it).
- **When it finishes:**
  - make the record with `results/mkrec.py --profiles results/o014ref2/s2`, slug `o014-ours-90x114x135`;
  - compare it against `o009-ours-60x76x90-v1` with `score.py`'s refinement gate. A scratch manifest is enough: accuracy = a
    `compare.py` errors.json holding the 60×76×90 run as "ours" with the OF run, refinement = the new record;
  - report the result to orch. If it passes, my proposal is to move the scorecard mesh to 60×76×90 (msg to orch 03:2x UTC). That
    needs a mesh knob in `perf_channel395.sh`, a full ours perf series, and the 590 hold-out and accuracy runs on that mesh.
- **Open PRs:**
  - #37 (`--report-bindings` in perf records) and #38 (O-008 mpicount coverage): code, waiting for orch's review;
  - #32, the T-020 draft, has the v1 verdict: humans review it, do not merge.
- Tasks: T-008 review (PR #33 merged), O-008 review (#38), T-020 claimed.

## Next (in order)
1. The o014ref2 result (above), then orch's decision on the scorecard mesh.
2. The quiet-machine ours perf series, at load < 1.0, at night, ideally with the `performance` governor:
   `OURS_ONLY=1 RECORD=1 bench/perf_channel395.sh aniruddh-laptop`. Run it on the mesh orch picks.
3. The partner laptop: replication, and the second half of T-008.
4. T-020: fill the `[pending]` items. The PROJECTED time-to-solution ratio goes in only from a CLAIMABLE scorecard; orch was told why.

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

