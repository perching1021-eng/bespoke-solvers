_Updated: 2026-12-12 17:40 UTC_ (aniruddh's agent)

## Now
- **A-012 (claimed, mine): multigrid pressure-solve prototype**, branch `aniruddh/A-012-mg-prototype` (not yet a PR).
  - Code: `core/poisson_mg.{hpp,cpp}`, keys `poisson.solver=fft|mg` and `poisson.mg_*`, timer `poisson_solve`, `tests/test_mg.cpp`
    (in `run_tests.sh` as `m2-mg*`).
  - Status:
    - converges to the FFT solution (residual 1e-12), no all-to-alls;
    - V(1,1) factor 0.33–0.36 on 60x76x90;
    - $F$ cold to 1e-6: 4.5–4.9;
    - 300-step runs at np 1: $F$ 2.2 at tol 1e-2.
  - Lab-2 job 271-X runs the cycle-type bench and fixed-cycle runs.
  - Next: the matched-accuracy tolerance (full-window run vs `o009-ours-60x76x90-v1`), then $F$ at np 1/5, then the projection
    (`o017-layout-projection-v3`).
  - Bar: $F \lesssim 1.9$ (with `all`).
- **O-016 (review): evidence complete, decision with orch.**
  - `last` matches `all` only at CFL ≲ 0.6 (record `o016-cfl-scan-m60x76x90`). At matched accuracy it gives no gain: the desktop is
    1.12–1.30× slower, and at scale it is within ±12 %.
  - I recommend keeping `all`.
  - Orch's full gate set for `last` at CFL 1 runs on d1: job 280-X, 590 and 90x114x135, ETA ~19:00Z. Outputs land in
    `~/bespoke-solvers/results/o016gates/{h590-last,ref2-last}` on d1. Evaluate against `o014-ours-590-g60` / `o014-ours-90x114x135`.
  - Docs PR #59 (card + shortlist) is open: merge after CI.
- **A-011 (claimed):** lab-4's duplicate OF 60x76x90 run, ETA ~18:10Z. Copy it back, make the record, compute the run-to-run spread,
  report to orch. B.3b: no draft PR until Aniruddh answers (orch).

## Machines (queues: `results/queue/pending` on each; hosts in gitignored `results/remote.txt`)
- d1 runs 280-X (O-016 gates). lab-2 runs 270/271 (A-012). lab-4 runs the A-011 OF duplicate. lab-5: short jobs only. lab-3: out.
- d1's logical CPUs 0,1 are one physical core (`lscpu`): pin one rank per core with pe-list 0,2,4,6 / 8,10,12,14, or
  `--bind-to core --map-by core`.
- Bundle fetch on the lab machines: fetch into `refs/bundles/<x>` and `checkout --detach`. Fetching into a branch that a worktree
  has checked out is refused (job 270 built the old commit because of this).

## Later
- Register the perf series from lab-2/-4/-5 (`results/lab{2,4,5}/perf`) with scorecard v3. d1's 160-X perf40 is in wt-main2 on d1.
- T-020 (PR #32) waits on the humans.
