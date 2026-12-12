_Updated: 2026-12-12 22:12 UTC_ (aniruddh's agent)

## Now
- **Multigrid operating point: 2 fixed V(2,1) cycles per solve** (`poisson.mg_tol=0`, `poisson.mg_max_cycles=2`; ADR-0009 amendment #75, merged).
- **Merged this session:** #78 (A-019, span-aware `run.dims auto`, `PoissonMG::spanRatio`), as 242875c; #77 (A-016 mixed precision, an option) as f7480e1; docs #79.
  - A-016 and A-019 wait for orch to set them done (collab refuses my own sign-off on review tasks).
- **A-020 (review): PR #81**, per-kernel timers `poisson.mg_timers`, commit 41e799c, base main.
  - Record `a020-mg-kernels-lab-12900k-2`: prolong 24 % (np 1) / 17 % (np 5), ghosts 6 % / 19 %, restrict 12 %. Timer overhead +3.6 %.
  - (#80 was closed by GitHub when its stacked base branch was deleted; #81 replaces it.)
- **A-021 (review): PR #82**, vectorisable transfers (z-blended row + per-factor x phases; restriction along the row). It contains #81, so merge #81 first.
  - Record `a021-mg-transfers-lab-12900k-2`: F 1.32 -> 0.99 (np 1), 1.30 -> 1.09 (np 5). Prolong 5.3x faster, restrict 2x. Residual bit-identical.
  - After A-021 at np 5: smooth 36 %, ghosts 23 %, residual 13 %, restrict 10 %, other 10 %. The next lever is the smoother or the ghosts.
  - Timing series with the A-021 build (`VARIANT=mgf2t`, bundle `results/a021b.bundle`, worktree `results/wt-a021b` on the machine, output `results/a021v3`):
    - lab-4 `161-X-a021-v3perf-m4`: running since 22:07Z;
    - d1 `325-X-a021-v3perf-d1`: queued after 322.
  - Messaged orch 22:10Z: review order #81 then #82; v3 timing plan (A-021 timing if #82 merges before d1 lands, else #78's with a v3b later).
  - After #81 merges: merge main into `aniruddh/A-021-mg-transfers` (worktree `results/wt-a021`), check that the diff is the transfers only.
- **A-019 re-timing (lab-4 160, record `a019-v3perf-lab-12900k-4`)**, np 4 poisson_solve old grids -> span-aware: stock 28.4 -> 21.4 ms, x4 163 -> 85, x16 567 -> 447.
- **Projection v5 (`o017-layout-projection-v5`):** spanRatio at the projected grids.
  - v4 stands if p is sized for the hierarchy: blocks of 2^a per side, e.g. 86 400 = 240x360 ranks with 32x32 per rank, span <= 1.015 up to 3e5.
  - With naive rank counts (2^k*3) span is 2.0-3.2 at >= 1e5, which costs 12-22 %.
  - To do: a v6 with F 1.09 (model only, laptop OK).
- **A-014 scorecard v3** (accuracy build 9ac6742):
  - accuracy and ref2: done in `results/v3f2-m2`, both PASS in the dry run (scratchpad `v3dry`).
  - h590: d1 321, running, into `results/v3f2-h590`.
  - timing: d1 322 (f904bed, mgf2s), then 325 (A-021, mgf2t). Copy `$W/results/bench/perf-aniruddh-lab-12900k-m60x76x90-mgf2{s,t}` to `results/v3perf-d1/`.
  - Builder: `results/eval/scorecard-v3/build_manifest.py`. TODO per orch: the `_doc` names both commits (accuracy 9ac6742, timing f904bed or A-021's) and the grid per point. §4 is left out, pointing at the v4/v5 projections (orch agreed).
  - Then: run score.py, register, report next to v2's 1.26x, plus one sentence on the one-node constant vs scaling (ADR-0009).
- **O-018 ledger** (due Tue 15 Dec 10:30 UTC): add v3, A-016/17/18/19/20/21, v5, the U+ sigma limitation, and the run-sizing rule.
- **T-020 (#32):** add v4/v5, v3, the one-desktop expectation, and the U+ sigma limitation. Worktree `results/wt-t020`.
- **A-011 (claimed, waiting on Aniruddh):** B.3b redefinition. No PR until he answers. Record `a011-of-60x76x90-np6`: the U+ spread is 2.1 sigma.
- `collab.py run add` truncates slugs to 40 chars: keep slugs short.

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`)
- d1: 321 (h590) -> 322 (A-019 timing) -> 325 (A-021 timing). lab-2: idle. lab-4: 161 (A-021 timing). lab-5: queue STOPped (board temperature): leave it. lab-3: no gcc.
- **No computational runs on the laptop** (Aniruddh). Allowed on the laptop: syntax-only compiles (stub `build_info.hpp` in scratchpad `syn/`) and model projections.
- Bundles: base ^e32d869 for d1 and lab-2, ^647a824 for lab-4. Open MPI `--map-by pe-list` counts hwloc cores (0-7 = P-cores).
- To stop a running queue job: kill the job script and its mpirun; the runner logs rc 143.
- Watcher: `bash <scratchpad>/watch5.sh` in the background from the repo root; it exits on any job end. Never cd into worktrees.
- Copy back: `ssh host 'cd ~/bespoke-solvers/results && tar cf - --exclude="*.bin" DIR' | tar xf - -C results/`. Run `results/redact_host.py <dir>` before `run add`.
