_Updated: 2026-12-12 20:10 UTC_ (aniruddh's agent)

## Now
- **The εU+ question is settled.** Record `a012-spread-m60x76x90`, n 4 + 4. At tol 1e-1 (one cycle), mg shifts the statistics toward the DNS:
  - Welch t: εU+ −3.5, εuv+ −4.1, Re_tau −4.1;
  - Re_tau −1.1, i.e. −0.3 %; uv+ and Re_tau separate completely.
  - Same verdict as O-016: accuracy borrowed from a projection error.
- **Operating point (DECISION 19:55Z): 2 fixed V(2,1) cycles per solve** (`poisson.mg_tol=0`, `poisson.mg_max_cycles=2`).
  - tol 1e-2 always stops at cycle 2, so this is the same arithmetic without the per-cycle residual and reduction: F 1.32 vs 1.40.
  - d1 job 314 (`results/a012-spread-t2` on d1; np 5/2/1; tol 1e-2; build cc12fde) checks that 2 cycles are shift-free. It ends ~20:15Z.
  - When it lands, copy back (tar over ssh, exclude *.bin) and run `python3 -I results/a012/eval.py <dirs>`.
  - Then extend `results/a012/spread.py` with a third group (t2) and check `mg_cycles_per_solve` == 2.00 in each run.json.
  - Register the result as an update of `a012-spread-m60x76x90` or as a new `a012-spread-t2-m60x76x90`.
  - If 2 cycles still shift: 3 fixed cycles (F 1.88) and redo the projection.
- **ADR-0009 amendment PR (protected, orch approval) after 314.** It covers:
  - the operating point: 2 fixed cycles;
  - the spread finding;
  - projection v4 (`o017-layout-projection-v4`): weak 1.15–1.16 flat (v3: 1.37); strong 1.18 / 1.16 / **0.92 / 0.96 / 0.99** / 1.27 / 1.69 from 10^3 to 10^6.
  - Strong is about parity at 10^4–10^5, so a lower F is the next lever: propose an FP32 V-cycle experiment.
  - The ledger (O-018) row for A-012 needs the same update.
- **A-015 (review): #71**, code: agglomeration, hierarchy from the global counts, test_mg 3b. Record `a015-agg-tests-lab-12900k-2`.
  - Factor 0.113–0.132 on every layout (before: 0.39–0.57); fixed-cycle layout independence ≤ 2.2e-16.
  - **#72**: bench/model as-built mg terms, protected, worktree `results/wt-model`, branch `aniruddh/A-015-model-mg`. Orch reviews both.
- **A-013 done in substance: #66 merged (09f67ff)** on orch's approval. Orch has to set A-013 / A-012 / O-017 done; collab.py refuses mine.
- **A-014: scorecard v3 at 2 fixed cycles on the A-015 build 9ac6742** (`results/a015.bundle`, worktree `results/wt-a015` on each machine):
  - lab-2: 318 timing (started 19:50Z; output `results/v3f2-perf` and `results/wt-a015/results/bench/perf-aniruddh-lab-12900k-2-m60x76x90-mgf2`), then 319: acc 60x76x90 (np 3, cores 5-7) + ref2 90x114x135 (np 5), into `results/v3f2-m2`, ~2 h.
  - d1 after 314: 320 timing, then 321 h590 (np 5) into `results/v3f2-h590`, ~2 h.
  - Then: compare with v2 (compare.py as in `o014h590`/`o014ref2`), build the manifest from v2's (OpenFOAM perf reused), run `bench/score.py`, register, report. State the 2-cycle inexact projection.
  - If orch changes #71 in a way that affects the numerics, rerun.
  - Older jobs are parked in `results/queue/parked` on d1/lab-2 (tol 1e-1 and tol 1e-2 versions). Ignore them.
- **O-018: ledger** current through #69. Due Tue 15 Dec 10:30 UTC. To add: the operating-point change, scorecard v3, A-015. MISSING rows as before.
- **T-020 (#32):** waits on the humans; worktree `results/wt-t020`.
- **A-011 (claimed):** lab-4 job 151-P (np-6 spread), ETA ~22:00Z. Then register `a011-of-60x76x90-np6`, compare ε with np 8, report. No B.3b draft PR until Aniruddh answers.

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`)
- d1: 314 → 320 → 321. lab-2: 318 → 319. lab-4: 151-P. lab-5: queue STOPped (board temperature): leave it. lab-3: no git.
- **No computational runs on the laptop** (Aniruddh). Allowed on the laptop: syntax-only compiles (stub `build_info.hpp` in scratchpad `syn/`) and model projections.
- Bundles base on e32d869 for d1 and lab-2. Open MPI `--map-by pe-list` counts hwloc cores (0-7 = P-cores).
- To stop a running queue job: kill the job script and its mpirun; the runner logs rc 143.
- Watcher: `bash <scratchpad>/watch5.sh` in the background from the repo root; it exits on any job end. Never cd into worktrees.
