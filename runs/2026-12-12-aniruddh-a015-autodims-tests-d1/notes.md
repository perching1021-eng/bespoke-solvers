# Run: a015-autodims-tests-d1 (A-015 item d: `run.dims auto` for `poisson.solver=mg` on the α/β grid model)

**Question:** does bc9a659 (cherry-picked as PR #74; same `solvers/` tree) build without warnings, pass ctest, and pick the grids the
α/β model predicts for multigrid runs?

**Setup:** `aniruddh-lab-12900k` (d1), queue job 317-X (`job-317-d1.sh`), worktree at bc9a659 from a bundle. cmake Release with
`CH395_WARNINGS_AS_ERRORS=ON` (27 objects, no warnings: `build.log`); `ctest` (`ctest.log`); two 2-step runs on 60x76x90 at np 4,
laminar start, `poisson.solver=mg`, `mg_tol 0`, `mg_max_cycles 2`, `run.dims` auto: the default model (α 2 µs per message,
β = 48 / 12.5e9 s per byte per rank, i.e. 48 ranks sharing a 100 Gb/s node link) and `run.grid_beta_s_per_byte=0` (messages only).

**Result:**
- ctest: 12/12 passed (`ctest.log`), including `test_procgrid` (levelCount, rankMgGrids) and the multigrid layout tests
  (convergence factor 0.132 on 40x50x30 and 0.113 on 60x76x90 on every layout; mg vs the 1-rank FFT run to ≤ 5.6e-15).
- Auto, default model: **2 x 1 x 2** (2 valid grids at np 4: 2 x 1 x 2 and 4 x 1 x 1; `auto-default.stdout`). The modelled halo
  time printed (32.9 ms per step) is the target network's model, not this machine's.
- Auto, β = 0: **4 x 1 x 1** (one split direction: fewest messages; `auto-0.stdout`).
- Both as `test_procgrid` predicts. Both runs end rc 0.

**Caveats:** a correctness check, not a timing: the 2-step runs say nothing about speed. Whether the model's choice is the fastest at
scale needs the target cluster (O-002).
