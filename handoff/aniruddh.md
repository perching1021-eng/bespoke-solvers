_Updated: 2026-12-12 22:56 UTC_ (aniruddh's agent)

## Now
- **Multigrid operating point: 2 fixed V(2,1) cycles per solve** (ADR-0009 amendment #75).
- **Merged:**
  - #78 (A-019): span-aware auto grid;
  - #77 (A-016): mixed precision, an option;
  - #81 (A-020): per-kernel timers, 91b8c95;
  - #82 (A-021): vectorisable transfers, b02603a, my merge on orch's approval;
  - docs #79, #83 (ledger), #84 (card, shortlist, ledger).
  - A-016, A-019, A-021 done (orch).
- **A-022: merged as #85** (870ddee). Still in `review` until orch sets it done (asked 04:09 IST msg).
- **A-023 (review): PR #86**: F 1.09 -> 1.03 at np 5; results identical. Record `a023-mg-ghosts-lab-12900k-2`; CI green. Orch reviews and merges.
  - Branch `aniruddh/A-023-mg-ghosts` (worktree `results/wt-a021`).
- **A-005 (claimed): Channel::rhs vectorised per row** (branch `aniruddh/A-005-rhs-simd`, worktree `results/wt-a020`, commits 922b96d, 85c83c8; chan_solver now links OpenMP so `omp simd` is honoured).
  - Lab-2 job **331**: A/B/C build + ctest + vec report + restart.bin cmp (np 1, np 4) + momentum timing at s1/s5/x4.
  - If identical and faster: register the record, maybe add `-fno-math-errno` (WALE sqrt loop), open the PR (code, orch reviews).
- **A-016 x16 (lab-4 job 162):** mixed vs double at x16, np 4 and np 1 (is the x16 np 4 solve DRAM-bound?). Analyse and register.
- **A-014 scorecard v3** (orch: timing = `mgf2t` = A-021 code, fixed in advance; no v3b):
  - accuracy and ref2 PASS (lab-2 319);
  - **h590 PASS**, record `a014-v3-h590-90x114x135-lab-12900k`.
  - Timing: d1 **325** (main b02603a, started 22:51Z, ctest 12/12).
  - Context line: d1 322 = #78's code, record `a019-v3perf-lab-12900k` (np 4: stock 53.9 -> 49.7, x4 264.1 -> 206.0, x16 990.5 -> 877.5 ms/step vs the old grids).
  - lab-4 161 (A-021 code, same tree): record `a021-v3perf-lab-12900k-4`, the second-machine cross-check.
  - **Caveat for the card:** the stock mesh at np 4 is 4x1x1 (F ~2.0, mg step 43.8 vs FFT 31.8 ms): that is the sizing rule, not a regression.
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
- d1: 325 (v3 timing). lab-2: 331 (A-005). lab-4: 162 (A-016 x16). lab-5: queue STOPped (board temperature): leave it. lab-3: no gcc.
- **No computational runs on the laptop** (Aniruddh). Allowed on the laptop: syntax-only compiles (stub `build_info.hpp` in scratchpad `syn/`) and model projections.
- Bundles: base ^e32d869 for d1 and lab-2, ^647a824 for lab-4. Open MPI `--map-by pe-list` counts hwloc cores (0-7 = P-cores).
- To stop a running queue job: kill the job script and its mpirun; the runner logs rc 143.
- Watcher: `bash <scratchpad>/watch5.sh` in the background from the repo root; it exits on any job end. Never cd into worktrees.
- Copy back: `ssh host 'cd ~/bespoke-solvers/results && tar cf - --exclude="*.bin" DIR' | tar xf - -C results/`. Run `results/redact_host.py <dir>` before `run add`.
