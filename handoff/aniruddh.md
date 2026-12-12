_Updated: 2026-12-12 20:30 UTC_ (aniruddh's agent)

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
  - **#76** docs: ledger A-012 row + §4 v4 row, kb card, shortlist. Branch `aniruddh/A-014-docs-op-point`, worktree `results/wt-docs15`. **I merge it after CI** (docs only); orch post-reviews.
- **Merged by orch 19:58Z:** #71 (A-015), #72 (model, protected), #73 (VARIANT guard). A-013 and A-015 done.
  - Per orch's #72 note, v4's notes now say: gather/scatter bytes are neglected, and 0.5 reductions per cycle is exact at fixed 2 cycles.
- **A-017 (claimed): cycle-shape scan, config only** (orch's lever #1).
  - lab-2 job `318b-X-a017-shapes-m2` runs after 318 and before 319, ~10 min. Output `results/a017-shapes` on lab-2.
  - Shapes: V(2,1)×2 (reference), V(1,1)×2, V(1,2)×2, W(1,1)×1, W(2,1)×1, V(2,1)×1. 3 repeats at np 5, plus `-res` runs at `mg_tol 1e-14`.
  - Summarise with `python3 -I results/a017/summ.py results/a017-shapes`.
  - **Adopt only if** the residual is ≤ V(2,1)×2's (~6e-3) and F is lower beyond the repeat spread. Then a shift test (4 runs vs FFT, as 314) and re-run the projection.
- **A-016 (open):** FP32 correction cycles. Orch's lever #2, after A-017. Not started.
- **A-014: scorecard v3 at 2 fixed cycles on the A-015 build 9ac6742** (`results/a015.bundle`, worktree `results/wt-a015`):
  - lab-2: 318 timing (x16 phase at 20:09Z; outputs `results/v3f2-perf` and `results/wt-a015/results/bench/perf-aniruddh-lab-12900k-2-m60x76x90-mgf2`), then 318b (A-017), then 319: acc 60x76x90 (np 3) + ref2 90x114x135 (np 5) into `results/v3f2-m2`, ~2 h.
  - d1: 320 timing (started 20:19Z), then 321 h590 (np 5) into `results/v3f2-h590`, ~2 h.
  - Then: compare with v2 (compare.py as in `o014h590`/`o014ref2`), build the manifest from v2's (OpenFOAM perf reused), run `bench/score.py`, register, report. State the 2-cycle inexact projection.
- **O-018: ledger** has the operating point, A-015 and v4 (in #76). Due Tue 15 Dec 10:30 UTC. Scorecard v3 is still to add.
- **T-020 (#32):** waits on the humans; worktree `results/wt-t020`. Needs v4 (supersedes v3's 1.37) and scorecard v3 when ready.
- **A-011 (claimed):** lab-4 job 151-P (np-6 spread), ETA ~22:00Z. Then register `a011-of-60x76x90-np6`, compare ε with np 8, report. No B.3b draft PR until Aniruddh answers.

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`)
- d1: 320 → 321. lab-2: 318 → 318b → 319. lab-4: 151-P. lab-5: queue STOPped (board temperature): leave it. lab-3: no gcc.
- **No computational runs on the laptop** (Aniruddh). Allowed on the laptop: syntax-only compiles (stub `build_info.hpp` in scratchpad `syn/`) and model projections.
- Bundles base on e32d869 for d1 and lab-2. Open MPI `--map-by pe-list` counts hwloc cores (0-7 = P-cores).
- To stop a running queue job: kill the job script and its mpirun; the runner logs rc 143.
- Watcher: `bash <scratchpad>/watch5.sh` in the background from the repo root; it exits on any job end. Never cd into worktrees.
