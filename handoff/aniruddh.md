_Updated: 2026-12-12 21:15 UTC_ (aniruddh's agent)

## Now
- **Multigrid operating point settled: 2 fixed V(2,1) cycles per solve** (`poisson.mg_tol=0`, `poisson.mg_max_cycles=2`). ADR-0009 amendment #75 merged. One cycle shifts the statistics; two do not (`a012-spread-t2-m60x76x90`).
- **A-019 (review): PR #78**, the span-aware `run.dims auto` for mg. It contains cf8555a (the case README fix that missed #74) and f904bed (`PoissonMG::spanRatio`, auto picks the cheapest halo within 5 % of the best span), both cherry-picked onto main.
  - Why: scorecard v3 timing (318 lab-2, 320 d1, run.dims auto) showed the mg solve not scaling with ranks. The auto grids (1x1x2, 2x1x2, 1x1x4) agglomerate the finest level; spans are 1.38 / 1.40 / 1.58.
  - Verification queued (code = f904bed, bundle `results/a019.bundle` ^647a824):
    - lab-4 `160-X-a019-v3perf-m4` (after A-011 151-P);
    - d1 `322-X-a019-v3perf-d1` (after 321).
    - Each runs a -Werror build, ctest, and the v3 timing series `VARIANT=mgf2s`. Outputs go to `results/a019/` and `results/bench/perf-<machine>-m60x76x90-mgf2s` on the machine.
  - When done: post the results on #78, register `a019-v3perf-<machine>`, report to orch.
- **#77 (A-016, approved by orch as an option):** it carries #78's commits through merges of #74's branch. After #78 merges: merge origin/main into `aniruddh/A-016-mg-mixed`, check that the diff is A-016 only, then merge after green CI (orch's OK). Not part of v3.
- **A-017 rejected, A-018 rejected** (`a018-smooth-layout-bench-lab-12900k`: layout gains 0–13 %; the colour pass is 0.72 ns/cell FP64). Next mg lever after v3: a per-kernel timer split (ghosts, smooth, residual, restrict, prolong) plus the `-fopt-info-vec` report in the same lab job.
- **Card/shortlist still to update** (docs PR) with A-016, A-017, A-018 and A-019.
- **A-014 scorecard v3** (build 9ac6742; accuracy is unaffected by the grid since mg is layout independent):
  - lab-2: 319, accuracy 60x76x90 (np 3) + ref2 90x114x135, into `results/v3f2-m2`, ~22:40Z.
  - d1: 321, h590, into `results/v3f2-h590`, ~23:00Z.
  - Timing: use 322 (d1, mgf2s), NOT 318/320 (superseded, logged DECISION).
  - Then: compare with v2, build the manifest from v2's `build_manifest.py` (record `scorecard-v2-o014`; OpenFOAM perf from d1's v2 records), run `bench/score.py`, register, report.
- **O-018 ledger** (due Tue 15 Dec 10:30 UTC): add scorecard v3. **T-020 (#32):** needs v4 and v3; worktree `results/wt-t020`.
- **A-011 (claimed):** lab-4 job 151-P (np-6 spread), ETA ~22:00Z. Then register `a011-of-60x76x90-np6`, compare ε with np 8, report. No B.3b draft PR until Aniruddh answers.

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`)
- d1: 321 → 322. lab-2: 319. lab-4: 151-P → 160. lab-5: queue STOPped (board temperature): leave it. lab-3: no gcc.
- **No computational runs on the laptop** (Aniruddh). Allowed on the laptop: syntax-only compiles (stub `build_info.hpp` in scratchpad `syn/`) and model projections.
- Bundles: base ^e32d869 for d1 and lab-2, ^647a824 for lab-4. Open MPI `--map-by pe-list` counts hwloc cores (0-7 = P-cores).
- To stop a running queue job: kill the job script and its mpirun; the runner logs rc 143.
- Watcher: `bash <scratchpad>/watch5.sh` in the background from the repo root; it exits on any job end. Never cd into worktrees.
