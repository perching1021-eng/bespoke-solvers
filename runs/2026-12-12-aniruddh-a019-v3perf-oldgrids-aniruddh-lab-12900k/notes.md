# Run: a019-v3perf-oldgrids-aniruddh-lab-12900k-2 (scorecard v3 timing on #74's auto grids: superseded, kept as A-019's evidence)

**What:** the timing series of scorecard v3 (A-014). Queue job 318 on `aniruddh-lab-12900k-2`, build 9ac6742 (A-015 agglomeration; `run.dims auto` from
#74's alpha/beta halo model, which ignores agglomeration). The command was `bench/perf_channel395.sh` with `MESH=60x76x90 DIMS=auto OURS_ONLY=1
VARIANT=mgf2` and `poisson.solver=mg, mg_guess=zero, mg_tol=0, mg_max_cycles=2`. The series are stock 60x76x45, x4 120x76x180 and
x16 240x76x360, at np 1/2/4, 5 repeats each. P-cores were pinned (`bindings.txt`). `perf.txt` is the job log. Each `ours-*/record/` is the harness record,
and each `ours-*/runs/*/run.json` is one run.

**Superseded for the scorecard** (DECISION logged 2026-12-12 21:06Z): v3 uses the re-timing with the span-aware auto
(A-019, PR #78, tag `mgf2s`).

**Result** (`solvetab.md`, from `solvetab.py`, medians over 5 repeats; `poisson_solve` = timer mean over ranks per timed step):

| series | np | grid | agglomerations | ms/step | poisson_solve ms/step | mg_comm ms/step | repeats |
|---|---|---|---|---|---|---|---|
| stock | 1 | 1x1x1 | 0 | 106.7 | 35.8 | 0.0 | 5 |
| stock | 2 | 1x1x2 | 1 | 75.0 | 37.1 | 2.3 | 5 |
| stock | 4 | 2x1x2 | 2 | 51.3 | 26.8 | 2.9 | 5 |
| x4 | 1 | 1x1x1 | 0 | 437.6 | 152.9 | 0.0 | 5 |
| x4 | 2 | 1x1x2 | 1 | 285.4 | 129.4 | 6.5 | 5 |
| x4 | 4 | 1x1x4 | 2 | 256.4 | 158.9 | 14.1 | 5 |
| x16 | 1 | 1x1x1 | 0 | 1828.6 | 686.5 | 0.0 | 5 |
| x16 | 2 | 1x1x2 | 1 | 1168.1 | 532.8 | 10.4 | 5 |
| x16 | 4 | 1x1x4 | 2 | 966.3 | 561.3 | 29.6 | 5 |

- **The mg solve does not scale with ranks on these grids.** np 1 → 4 changes `poisson_solve` by 0.75–0.79× (stock), 1.04–1.07× (x4) and 0.82–0.83× (x16).
  The whole step speeds up 2.0–2.1×, 1.65–1.71× and 1.84–1.89×.
- **The cause is agglomeration of large levels**, shown in each run's `poisson_mg_levels`. The z blocks don't divide the coarsening factor, so a level
  moves to fewer ranks. On stock np 4 (2x1x2) and x4 np 4 (1x1x4), level 1 (half the cells) goes to half the ranks, and level 3 (stock) or
  level 2 (x4) goes to one rank. At np 2 (1x1x2), level 1 (stock) or level 2 (x4) goes to one rank. `PoissonMG::spanRatio` (#78) measures the critical-path work over the
  hierarchy relative to a perfect distribution: 1.38 (60x90 on 1x1x2), 1.40 (2x1x2) and 1.58 (120x180 on 1x1x4). The grids #78 picks
  give 1.01 (2x1x1), 1.09 (4x1x1) and 1.02 (4x1x1 on 120x180); see `test_procgrid`.
- **x16 agglomerates later** (level 2 or 3, 1/8 of the cells or fewer), yet its solve gains only 1.29× from np 1 to 2. The likely reason is that the smoother is
  DRAM-bound there (ASSUMED: not measured with counters; caveat below), so a better grid helps x16 less.
- `mg_comm` (time inside the multigrid's MPI calls) is 3–30 ms per step at np 4. That is the agglomeration and gather traffic plus the wait
  on the ranks that hold the agglomerated levels.

**Caveats:** the step speedups here are the desktops' (shared memory, 2 DRAM channels). With large blocks (x4/x16) the smoother is probably
DRAM-bound, so even a perfect grid would scale less than linearly here.
