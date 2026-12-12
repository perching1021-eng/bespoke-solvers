_Updated: 2026-12-12 18:30 UTC_ (aniruddh's agent)

## Now
- **A-012 (review): multigrid pressure solve, PR #60** (orch reviews). Branch `aniruddh/A-012-mg-prototype`.
  - Code: `core/poisson_mg.{hpp,cpp}`; keys `poisson.solver=fft|mg` and `poisson.mg_*`; timer `poisson_solve`; `tests/test_mg.cpp`
    (in `solver_m2` as `m2-mg*`).
  - Final algorithm (c8fda9c): V(2,1) with a $y$-line red-black smoother; coarsening by 2 or 3 in x/z (5/7 fallback); exact
    separable-DFT coarsest solve; guess zero.
  - Results, record `a012-mg-round3-m60x76x90-lab-12900k-2`:
    - one cycle per solve meets tol 1e-1;
    - **$F$ 0.79 at np 1 and 0.85 at np 5**; tol 1e-2 gives 1.46 / 1.40;
    - step at np 5: 25.6 against FFT's 27.8 ms.
  - Accuracy at tol 1e-1: within $2\sigma$ and ADR-0003 passes. This is d1 job 290, record `a012-acc-m60x76x90-lab-12900k`, run on
    the older build dd1cf9d at 1.73 cycles per solve.
  - **d1 job 291** (queued, starts after 290 ends ~18:13Z) does two things:
    - the full ctest of c8fda9c;
    - full-window accuracy at tol 1e-1 (np 5) and fixed 1 cycle (np 3), into `results/a012-acc2` on d1.

    Evaluate with `python3 -I results/a012/eval.py <dirs>`. This is the final confirmation for the PR.
  - Trend: lab-2 job 273 shows 2 cycles to 1e-3 from 40x50x60 to 240x76x360. $F$ at np 1 falls with mesh size (1.54 → 1.20) and
    rises at np 5 (memory-bound). Record `a012-mg-trend-lab-12900k-2`.
  - PROJECTED, record `o017-layout-projection-v3`: multigrid with the measured inputs gives a weak ratio of **1.37, flat to $10^6$**,
    and strong 1.13–2.75. The as-built layout gives 0.70 → 0.28.
  - When 291 lands: copy back `results/a012-acc2`, evaluate, register `a012-acc2-m60x76x90-lab-12900k`, and comment on #60.
  - Proposed next (told orch): multigrid as the O-017 route, then an $x$-$z$ decomposition with coarse agglomeration.
- **O-018 (claimed): performance ledger, PR #61** (docs-only; merge after CI), branch `aniruddh/O-018-performance-ledger` (worktree `results/wt-o018`).
  - `docs/reports/performance-ledger.md`, first full version. Docs-only: merge after CI, then tell orch.
  - The branch also carries the kb sigma fix: O-016's U+ shift is 2.6× the $2\sigma_\text{comb}$ tolerance, not "2.6σ".
  - Gaps are listed at the end of the ledger (A-001 energy test, A-003 "3×", extrap guess, OMP test, flow rate, scorecard v3).
- **O-016 (review):** decision is not adopted; orch has to set it to done.
- **A-011 (claimed):** lab-4's np-8 duplicate is bitwise identical to d1's (noted in `a011-of-60x76x90`).
  - Spread run: lab-4 job 151-P, np 6, ETA ~22:00Z. Then register `a011-of-60x76x90-np6`, compare ε with the np-8 run, and report to orch.
  - No B.3b draft PR until Aniruddh answers.

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`)
- d1: 291 (A-012 final-build ctest + accuracy, ETA ~19:00Z). lab-2: idle. lab-4: 151-P (A-011 np-6 spread). lab-5: short jobs only. lab-3: out.
- **No computational runs on the laptop** (Aniruddh): builds, tests and runs all go to the lab queues.
- Open MPI `--map-by pe-list=...` counts hwloc CORES (0-7 = P-cores, 8-15 = E-cores on the 12900K), not hardware threads. Check
  `--report-bindings`.
- Bundle fetch on the lab machines: fetch into `refs/bundles/<x>`, then `checkout -f --detach`.

## Later
- Register the perf series from lab-2/-4/-5 (`results/lab{2,4,5}/perf`) with scorecard v3.
- T-020 (PR #32) waits on the humans. The sigma fix is pushed (0831898). Add an A-012 bullet once its PR lands.
