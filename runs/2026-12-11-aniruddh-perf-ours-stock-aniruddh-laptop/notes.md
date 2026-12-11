# Run: perf-ours-stock

**Question:** T-018: our solver's time per step at stock (40x50x60 per box, time.cfl 1.0, FFTW measure+wisdom), aniruddh-laptop
**Setup:** `bench/perf_channel395.sh aniruddh-laptop` (PR #23). Tree: main + PR #18 + PR #20 + PR #23 (scratch merge in
`results/wt-t018`; the merge's only conflict was the comment table in `main.cpp`).
- Machine: i5-12450H; ranks on P-cores 0–3 (`--bind-to core --map-by core`; core ids 0–3 are the P-cores); 1 thread per rank.
  Governor `powersave` (no sudo). Night run on an idle machine: the 1-min load was below 1.0 at the start; later load is our own ranks.
- Sizes replicate the stock box in $x$ and $z$ (spec `performance.sizes`): stock 1x1, x4 2x2, x16 4x4.
- **Ours:**
  - 40x50x60 cells per box (the T-017 scorecard mesh), `time.cfl 1.0`;
  - FFTW `measure` with a wisdom file per (size, np);
  - laminar start; 5 warm-up steps excluded; wall time per step from `run.json`.
  - Its cost per step does not depend on the flow (direct Poisson solver). The manifest takes dt from the accuracy run
    `t017-z2-cfl10` (mean 0.2725).
- **pimpleFoam (v2606):**
  - stock numerics and $\Delta t = 0.2$ (A-009);
  - starts from the stock turbulent field, tiled for x4/x16 (`tile_case.py`; verified periodic);
  - `simple` decomposition 1 x py x pz, the same pencils as ours;
  - time per step from `ExecutionTime`, 5 warm-up steps excluded; np 1 also launched by `mpirun`, so it is pinned.
- 5 repeats per point; median and spread $(\max-\min)/\text{median}$.

**Use:** the scorecard's perf evidence (ADR-0007 gates 5–7) on machine 1 of 2. No speedup may be quoted until `bench/score.py`
says CLAIMABLE, which needs the second machine.
