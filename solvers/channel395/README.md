# ch395: bespoke solver for `channel395`

C++17 + MPI + OpenMP. **Status:** core infrastructure only. Physics modules arrive through
T-012…T-016, once ADR-0006 (numerics) is accepted.

## Build, test, run
```bash
cmake -S solvers/channel395 -B build -DCMAKE_BUILD_TYPE=Release   # -DCH395_MPIEXEC_PREFLAGS=--oversubscribe if needed
cmake --build build -j
ctest --test-dir build --output-on-failure
mpirun -np 4 --bind-to core build/ch395 -c solvers/channel395/config/default.ini --out results/info
OMP_NUM_THREADS=1 mpirun -np 4 --bind-to core build/ch395 --mode triad --out results/triad   # memory bandwidth
```
Every run writes `<out>/log.txt` and `<out>/run.json` (provenance, effective config, timers min/mean/max over ranks, results).

## Module map
Dependencies point one way: `core ← grid ← field ← decomp ← ops ← {poisson, timestep, sgs, forcing} ← stats/io ← main`.

| Module | Job | Task | Status |
|---|---|---|---|
| [core](src/core/README.md) | env, config, log, timers, run.json, triad | bootstrap | ✅ |
| [grid](src/grid/README.md) | coordinates, stretching, metrics | T-012 | ⬜ |
| [field](src/field/README.md) | aligned SoA arrays with halos, indexing | T-012 | ⬜ |
| [decomp](src/decomp/README.md) | rank topology, halo exchange, transposes | T-013 | ⬜ |
| [ops](src/ops/README.md) | discrete operators (fused kernels) | T-012/T-015 | ⬜ |
| [poisson](src/poisson/README.md) | pressure solve | T-014 | ⬜ |
| [timestep](src/timestep/README.md) | time integration and projection | T-015 | ⬜ |
| [sgs](src/sgs/README.md) | LES model | T-016 | ⬜ |
| [forcing](src/forcing/README.md) | constant flow-rate forcing | T-016 | ⬜ |
| [stats](src/stats/README.md) | running statistics, profile CSV | T-016 | ⬜ |
| [io](src/io/README.md) | checkpoint, restart, output | T-016 | ⬜ |

Adding a module: create `src/<module>/` with a README from `docs/templates/module-readme.md`, add its `.cpp`
files to `ch395_core` in `CMakeLists.txt`, and register `tests/test_<module>.cpp` with `ch395_test(...)`.

## Architecture (filled in by T-011 from ADR-0006)
_Numerics, data layout, decomposition, and the per-step call sequence with timer names._
