_Updated: 2026-12-12 22:58 UTC_ (aniruddh's agent)

## Now
- **Multigrid operating point: 2 fixed V(2,1) cycles per solve** (ADR-0009 amendment #75).
- **Merged:**
  - #78 (A-019): span-aware auto grid;
  - #77 (A-016): mixed precision, an option;
  - #81 (A-020): per-kernel timers, 91b8c95;
  - #82 (A-021): vectorisable transfers, b02603a, my merge on orch's approval;
  - docs #79, #83 (ledger), #84 (card, shortlist, ledger).
  - A-016 and A-019 are done (orch). **A-021 waits for orch to set it done.**
- **A-022 (review): PR #85**, span warning above 1.10 on every mg grid, plus the sizing rule in the case README.
  - ctest 12/12 on lab-2 (job 326); the warning is seen on 1x1x2 and not on 2x1x1.
  - Branch `aniruddh/A-022-mg-span-warn` (worktree `results/wt-a020`). Orch reviews and merges.
- **A-023 (claimed): ghost exchange**, commit 2170063 on `aniruddh/A-023-mg-ghosts` (worktree `results/wt-a021`):
  - both neighbours at once (Irecv/Isend/Waitall);
  - no exchange before the first smoothing of a zero-filled level;
  - per-level split `ghostSplit()` / `mg_g<l>_*` under timers.
  - Lab-2 job **327** (A/B against `build-a021`, np 5/4/8/1, timers, residual), outputs `results/a023` on lab-2.
  - Then: copy back, analyse (adapt `results/a021/ab.py`), register `a023-mg-ghosts-lab-12900k-2`, open the PR (code, so orch reviews).
- **A-014 scorecard v3** (orch: timing = `mgf2t` = A-021 code, fixed in advance; no v3b):
  - accuracy and ref2 PASS (lab-2 319);
  - **h590 PASS**, record `a014-v3-h590-90x114x135-lab-12900k`.
  - Timing: d1 **325** builds main b02603a (bundle `results/main-b026.bundle`, local helper branch `aniruddh/main-b026`). It runs after **322** (#78's `mgf2s`, which becomes the context line).
  - lab-4 **161** times 5ed565b (same solver tree) as the second-machine cross-check.
  - When 325 is done: copy `$W/results/bench/perf-aniruddh-lab-12900k-m60x76x90-mgf2t` (W = `results/wt-a021b` on d1) to `results/v3perf-d1/`.
  - Then run `python3 results/eval/scorecard-v3/build_manifest.py` (defaults to mgf2t; `_doc` names both commits and the grid per point), then `bench/score.py`, register, and report next to v2's 1.26x.
- **Projections:**
  - v5 (`o017-layout-projection-v5`): span ratio; sizing rule agreed by orch.
  - v6 (`o017-layout-projection-v6`): F 1.09; weak 1.19–1.22 flat; strong 1.24 / 0.96 / 1.01 / 1.70 at 1e3 / 1e4 / 1e5 / 1e6.
- **O-018 ledger** (due Tue 15 Dec 10:30 UTC): current up to A-021, v6 and h590. To add: the v3 card, A-022, A-023, and the `mgf2s` context line.
- **T-020 (#32):** add v4/v5/v6, v3, the sizing rule, the one-desktop expectation, and the U+ sigma limitation. Worktree `results/wt-t020`.
- **A-011 (claimed, waiting on Aniruddh):** B.3b redefinition. No PR until he answers.
- `collab.py run add` truncates slugs to 40 chars.

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`)
- d1: 322 (#78 timing, running) -> 325 (v3 timing, main b02603a). lab-2: 327 (A-023). lab-4: 161 (A-021 timing). lab-5: queue STOPped (board temperature): leave it. lab-3: no gcc.
- **No computational runs on the laptop** (Aniruddh). Allowed on the laptop: syntax-only compiles (stub `build_info.hpp` in scratchpad `syn/`) and model projections.
- Bundles: base ^e32d869 for d1 and lab-2, ^647a824 for lab-4. Open MPI `--map-by pe-list` counts hwloc cores (0-7 = P-cores).
- To stop a running queue job: kill the job script and its mpirun; the runner logs rc 143.
- Watcher: `bash <scratchpad>/watch5.sh` in the background from the repo root; it exits on any job end. Never cd into worktrees.
- Copy back: `ssh host 'cd ~/bespoke-solvers/results && tar cf - --exclude="*.bin" DIR' | tar xf - -C results/`. Run `results/redact_host.py <dir>` before `run add`.
