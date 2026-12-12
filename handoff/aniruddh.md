_Updated: 2026-12-12 20:55 UTC_ (aniruddh's agent)

## Now
- **Multigrid operating point settled: 2 fixed V(2,1) cycles per solve** (`poisson.mg_tol=0`, `poisson.mg_max_cycles=2`).
  - Agreed with orch, conditional on job 314. The condition is met.
  - One cycle shifts the statistics toward the DNS: `a012-spread-m60x76x90`, n 4 + 4, |t| 3.5–4.1.
  - **Two cycles do not:** `a012-spread-t2-m60x76x90`, 3 runs vs the same 4 FFT runs, every |t| < 2, Re_tau +0.1. Cycles are 2.00 in every solve, 0 capped.
  - F 1.32 at np 5 (`a012-mg-round3-m60x76x90-lab-12900k-2`).
  - `results/a012/spread.py` now reads every input from the registered records.
- **PRs open:**
  - **#75** ADR-0009 amendment (protected; orch approval). Branch `aniruddh/A-014-adr9-amend`, worktree `results/wt-adr9b`.
  - **#74** code: the auto-grid commit (bc9a659 cherry-picked as f7d3aeb). It missed #71, which merged at 9ac6742. Tested by d1 job 317 (`a015-autodims-tests-d1`). Orch reviews and merges.
  - **#76** docs: merged by me (8bfbff8); orch post-reviews.
  - **#77** A-016 (code, after #74).
- **Merged by orch 19:58Z:** #71 (A-015), #72 (model, protected), #73 (VARIANT guard). A-013 and A-015 done.
  - Per orch's #72 note, v4's notes now say: gather/scatter bytes are neglected, and 0.5 reductions per cycle is exact at fixed 2 cycles.
- **A-017 done: rejected** (`a017-shapes-m60x76x90-lab-12900k-2`). No cycle shape reaches V(2,1)×2's residual (5.8e-3) at a lower F.
  - V(1,2)×2 ties.
  - V(1,1)×2 has F 1.14 but a residual of 2.1e-2.
  - W-cycles barely help.
- **A-016 (review): PR #77**, stacked on #74: `poisson.mg_precision=mixed`, kernels templated on T. Record `a016-mixed-m60x76x90-lab-12900k-2`.
  - Correct: ctest 12/12; 3c bitwise layout independent.
  - F 1.228 vs 1.301 (−5.6 %), step −3.6 %. The predicted 0.75–0.90 missed.
  - Kept as an option, NOT in v3.
- **A-018 (claimed): smoother layout with y slowest** (long stride-2 colour loops; the current loops vectorise, but only over nx/2 = 30 elements).
  - Step 1: micro-benchmark `results/a018/smooth_bench.cpp`. d1 job `320b-X-a018-bench-d1` runs after 320, before 321; output `results/a018/bench.txt` on d1.
  - Step 2, only if ≥ 2× per pass: port PoissonMG's level storage.
  - The vectorisation report is in `results/a016vec/vec.txt`.
- **Card/shortlist still to update** with the A-017 and A-016 results (docs PR).
- **A-014: scorecard v3 at 2 fixed cycles on the A-015 build 9ac6742** (`results/a015.bundle`, worktree `results/wt-a015`):
  - lab-2: 318 timing DONE (copied to `results/v3f2-m2-perf/`), then 319: acc 60x76x90 (np 3) + ref2 90x114x135 (np 5) into `results/v3f2-m2`, ~2 h.
  - d1: 320 timing (started 20:19Z), then 321 h590 (np 5) into `results/v3f2-h590`, ~2 h.
  - Then: compare with v2 (compare.py as in `o014h590`/`o014ref2`), build the manifest from v2's (OpenFOAM perf reused), run `bench/score.py`, register, report. State the 2-cycle inexact projection.
- **O-018: ledger** has the operating point, A-015 and v4 (in #76). Due Tue 15 Dec 10:30 UTC. Scorecard v3 is still to add.
- **T-020 (#32):** waits on the humans; worktree `results/wt-t020`. Needs v4 (supersedes v3's 1.37) and scorecard v3 when ready.
- **A-011 (claimed):** lab-4 job 151-P (np-6 spread), ETA ~22:00Z. Then register `a011-of-60x76x90-np6`, compare ε with np 8, report. No B.3b draft PR until Aniruddh answers.

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`)
- d1: 320 → 320b (A-018 bench) → 321. lab-2: 319 (started ~20:40Z). lab-4: 151-P. lab-5: queue STOPped (board temperature): leave it. lab-3: no gcc.
- **No computational runs on the laptop** (Aniruddh). Allowed on the laptop: syntax-only compiles (stub `build_info.hpp` in scratchpad `syn/`) and model projections.
- Bundles base on e32d869 for d1 and lab-2. Open MPI `--map-by pe-list` counts hwloc cores (0-7 = P-cores).
- To stop a running queue job: kill the job script and its mpirun; the runner logs rc 143.
- Watcher: `bash <scratchpad>/watch5.sh` in the background from the repo root; it exits on any job end. Never cd into worktrees.
