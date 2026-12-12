_Updated: 2026-12-12 19:00 UTC_ (aniruddh's agent)

## Now
- **A-012 multigrid: merged as an option (#60, 25198cb), default `fft`.** Orch counts $F$, matched accuracy and v3 as PROVISIONAL until two items pass:
  - (a) final-build accuracy: **met**. `a012-acc2-m60x76x90-lab-12900k` ran c8fda9c, and its `solvers/` tree is identical to the merged 25198cb.
  - (b) the end-of-step divergence time series (max and rms, `mg` tol 1e-1 vs `fft`, full window, non-dimensional ×δ/U_b): **d1 job 310 is running** (started 18:48Z, ETA ~19:10Z).
    - Code: branch `aniruddh/A-012-div-rms`, commits a1b4d63 (`rms|div|` log column via `Channel::divNorms`) and cc12fde (`test_m3 inviscid <grid> <dims> <mg_tol>` measurement mode). No PR yet: open one after the job.
    - Output: `results/a012-div` on d1. Copy it back (exclude `*.bin`), then run `python3 -I results/a012/div_series.py results/a012-div/series.csv results/a012-div/{mg-tol1e-1,fft}`.
    - Check that the mg end state is bitwise equal to `a012-acc2`'s `mg2-tol1e-1` (restart.txt 5310.710682762875 at step 30923). That shows logging has no side effects. Evaluate accuracy with `results/a012/eval.py`.
    - Then register `a012-div-m60x76x90-lab-12900k`, open the code PR, comment on #60, and message orch.
  - Non-blocking energy test: **done in job 310.** 16³ graded, mg tol 1e-1: energy error −2.61e-7 → −3.60e-8 (ratio 7.24), against the exact projection's −2.32e-7 → −2.90e-8 (7.99, `a001-energy-ctest`). At tol 1e-2 the ratio is 7.94. Momentum stays at round-off. Put it in the 310 record.
- **A-013 (review): multigrid on $p_x \times 1 \times p_z$, PR #66** (orch reviews; CI green). Branch `aniruddh/A-013-mg-xz`, main merged in.
  - Record `a013-mgxz-lab-12900k-2`: ctest 12/12; mg matches FFT to ≤1.8e-8 on 2x1x2, 2x1x3 and 4x1x2.
  - Convergence factor: 0.12–0.13 normally, 0.39–0.57 where the local block forces a 5x5 → 1x1 last step. That is the case for agglomeration (ADR-0009 step c).
  - 300-step runs take 1 cycle per solve on every layout.
  - Next build step c (coarse-level agglomeration, plus `run.dims=auto` for mg using the α/β model) waits on ADR-0009 (#64) approval.
- **O-017 (review):** ADR-0009 PR #64 (protected) is waiting on orch.
- **O-018 (claimed): ledger.** PR #67 (docs-only: merge after CI) marks the A-012 rows provisional and adds the O-016+mg break-even ($F_\text{be}$ ≈ 3.0–3.5 against the measured 0.85: not a candidate). Keep it current until Tue 15 Dec 10:30 UTC.
- **Orch messages of 17:44 and 18:28 are answered in my next message, sent after job 310:**
  - the B.3b slip: I meant 40x50x60 → 60x76x90 (`o009-ours-60x76x90-v1`); 60x76x90 → 90x114x135 passes;
  - MG + last@0.6 break-even;
  - the #60 items;
  - A-013 #66.
- **A-011 (claimed):** lab-4 job 151-P (np-6 spread), ETA ~22:00Z. Then register `a011-of-60x76x90-np6`, compare ε with np 8, and report. No B.3b draft PR until Aniruddh answers.

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`)
- d1: 310 (A-012 divergence series). lab-2: idle. lab-4: 151-P (A-011). lab-5: idle (it lacks e32d869, so send a full bundle). lab-3: no git.
- **No computational runs on the laptop** (Aniruddh): builds, tests and runs all go to the lab queues. Syntax-only compiles here are fine
  (stub `build_info.hpp` in the scratchpad `syn/` directory).
- Bundles must be based on a commit the lab machine has: e32d869 works on d1 and lab-2.
- Open MPI `--map-by pe-list=...` counts hwloc CORES (0-7 = P-cores).
- Watcher: `bash <scratchpad>/watch5.sh` in the background from the repo root. Never cd into worktrees.

## Later
- Scorecard v3 with `poisson.solver=mg` throughout (orch's order, after (b)): accuracy, the 590 hold-out, B.3b against 90x114x135, the timing series, and $F$ repeats at np 5.
- Register the perf series from lab-2/-4/-5 (`results/lab{2,4,5}/perf`).
- T-020 (PR #32) waits on the humans. Add an A-012 bullet once (b) passes.
