# Module: core

**Status:** implemented · infra: bootstrap (ADR-0002) · plumbing: salvaged 2026-12-11 (tasks T-012, T-013, T-014 in review)

## Purpose
Two layers (namespaces not unified yet; cosmetic, optional):
- **Infrastructure** (`ch395::core`): run environment (MPI + OpenMP init, command line), configuration, logging, phase timers,
  the `run.json` report, and a STREAM-triad bandwidth benchmark.
- **Structured-grid plumbing** (`core`, salvaged): reusable by any solver on a box periodic in $x$ and $z$ with walls in $y$:
  | File | What |
  |---|---|
  | `decomp.hpp/.cpp` | 3D process grid (`blockSplit`); `MPI_PROC_NULL` only in $y$ (walls) |
  | `procgrid.hpp/.cpp` | process-grid chooser for the $1 \times p_y \times p_z$ x-pencils (A-003): `gridValid` ($p_y \le \min(N_y, N_z)$, $p_z \le \min(N_x, N_z)$, the Poisson solver's three layouts), `gridCost` (per-rank communication time per step: halo messages and bytes from the exchange plan, plus $(P-1)$ partners and $8n(P-1)/P$ bytes per all-to-all; the model of `bench/model/geometry.py`), `rankGrids` (every valid factorisation, cheapest first). $\alpha$, $\beta$ are `GridModel` fields set from runtime config (rule 10); defaults = the spec's ASSUMED network. Tested by `tests/test_procgrid.cpp`, and by `tests/comm_plan_test.py`: the defaults, the solver's measured traffic per step (`CommStats`) and `bench/eval/spec.json`'s plan and network agree exactly. The pairwise $(P-1)\alpha$ all-to-all latency is pessimistic at large $P$ (MPI uses $\sim\log_2 P$-round algorithms for small messages) |
  | `field.hpp` | one ghost layer, $x$ fastest |
  | `comm.hpp/.cpp` | halo exchange (one message per neighbour for all fields; `exchangeAll` fills edges and corners in three directional passes); global reductions **with counters** |
  | `fieldio.hpp/.cpp` | MPI-IO with subarray types |
  | `transpose.hpp/.cpp` | general box-to-box `Alltoallv` (both sides compute the same intersections, so no extra messages) |
  | `poisson_fft.hpp/.cpp` | FFTW r2r half-complex in $x$ and $z$, Thomas in $y$, singular mode pinned: 4 all-to-alls, 0 reductions per solve. `FftOptions`: plan flag (`estimate` default, `measure`, `patient`, `exhaustive`) and an optional wisdom file. Rank 0 reads it and broadcasts it; if the file is new and the flag is not `estimate`, all ranks' wisdom is gathered and written once. `planSeconds()`, `wisdomRead()`, `wisdomWritten()` (A-002, rule 10), `transposeSeconds()` (wall time in the 4 transposes, accumulated; the `transpose` timer, A-003). The run that *creates* the wisdom (each rank measures on its own) is not bitwise-reproducible by later runs that import the merged wisdom, so make the wisdom in an untimed run first, as `bench/perf_channel395.sh` (T-018) does |
  | `poisson_mg.hpp/.cpp` | **A-012 prototype** (`poisson.solver = mg`): geometric multigrid on the same operator as `PoissonFFT`, halo exchanges only. Smoother: $y$-line Gauss-Seidel, red-black in $(i+k)$ (one Thomas solve over the whole of $y$ per line, factors precomputed per level). Coarsening in $x$ and $z$ only, by 2 or 3 (`maxFactor`; a 5→1 step leaves modes that neither grid reduces), a direction only while its spacing is below `aniso` (2) times the smallest coarsenable one (60x76x90 has $\Delta x = 3\Delta z$: $z$ is coarsened alone first). Cell averages down, bilinear in $x, z$ up, rediscretised coarse operators. The coarsest grid (5x76x5 on 60x76x90) is gathered on every rank (`MPI_Allgather`, counted with the reductions) and solved by a separable DFT in $x, z$ + Thomas in $y$, singular mode pinned. The constant is fixed like `PoissonFFT`'s (the $x$-$z$ mean of the last $y$ row is 0). `MgOptions`: `tol` (relative residual; one all-reduce per cycle, which also carries the constant; 0: fixed `maxCycles`, one all-reduce per solve), `maxCycles`, `pre`/`post` sweeps, `warm` (start from the previous solution × `solve()`'s `guessScale`; default off: in runs the previous stage's increment is a worse start than 0), `aniso`, `gamma` (1: V-cycle, 2: W-cycle), `maxFactor`. Defaults V(2,1): the bench (`test_mg ... bench`) found it fastest to $10^{-3}$. Runs on a $p_x \times 1 \times p_z$ grid ($y$ whole; A-013) with $N_x \bmod p_x = 0$ and $N_z \bmod p_z = 0$. The hierarchy is the 1-rank one on every layout (A-015): the factors come from the global counts, and where a rank's block does not divide by the next factor the level is first **agglomerated**. Each group of $g_x \times g_z$ neighbouring ranks ($g$ the smallest divisor of $p_x$, resp. $p_z$, that makes the merged block divide) gathers its blocks on the group's leader (`MPI_Gather` on a group communicator); the leaders carry on with a Cartesian communicator of their own; the correction goes back by `MPI_Scatter`, and the other ranks wait there. An agglomerated level is the same grid and is not smoothed (a pass-through), so a fixed number of V- or W-cycles gives the 1-rank result to round-off on any layout. $x$ ghosts are one packed face per side, then $z$ ghosts are whole planes with the $x$ ghosts included, so corners are right. Red-black parity is taken from global indices. The coarsest grid is gathered (`MPI_Allgather`) over the ranks still holding it, at most its $x$-$z$ cell count, never all $p$ (refused above 4096 $x$-$z$ cells). Convergence: the 1-rank factor on every layout (0.1–0.15 per V(2,1) on 60x76x90). Before A-015 it was 0.39–0.57 on layouts whose blocks could not coarsen (e.g. 40x50x30 on 6 ranks). Counters: `solves()`, `cycles()`, `capped()`, `lastResidual()`, `commSeconds()`, `coarsestRanks()`; `describe()` lists the levels, with agglomerations as `[4x1x2 -> 2x1x1 ranks]` |

The rest of this file documents the infrastructure layer.

## Interface
| Header | What |
|---|---|
| `env.hpp` | `Env` (comm, rank, size, threads, `cfg`, `log`, `timers`, `metrics`, `info`); `init(argc, argv, aliases)`/`finalize()` are collective; `aliases` maps a program's short options to config keys (`{"-dt", "time.dt"}`) or to long options (`{"-out", "--out"}`); `fatal(env, msg)` aborts all ranks |
| `config.hpp` | `cfg.get<T>("section.key", default)`, `cfg.require<T>(key)`; rank 0 reads the file and broadcasts it; every value used is recorded for `run.json`; `cfg.record(key, value)` adds a value derived elsewhere (e.g. from the grid file) to that record |
| `log.hpp` | `env.log.info("fmt %d", x)` (printf-style, format-checked); rank 0 only unless `run.log_all_ranks = true`; also writes `<out>/log.txt` |
| `timer.hpp` | `int id = timers.id("poisson")` once, then `auto s = timers.scope(id);` in the loop (no allocation); `add(id, seconds, calls)` for time a module measured itself; `reduce()` gives min/mean/max over ranks |
| `report.hpp` | writes `<out>/run.json` (schema in `docs/performance-methodology.md` §6–7) |
| `triad.hpp` | `--mode triad`: memory bandwidth, MPI × OpenMP (T-008) |

Command line: `ch395 [-c config.ini] [--set section.key=value]... [--out DIR] [--mode info|triad]`. `channel395` (the solver, `src/case/main.cpp`)
uses the same `Env`, plus its aliases.

## Performance notes
Timers use `MPI_Wtime` with id-based start/stop (no allocation or lookup in the hot path). Don't put timers inside innermost loops.

## Tests
Plumbing: `tests/test_m1.cpp` (8 layouts) and `tests/test_m2.cpp` (9 layouts). `tests/test_mg.cpp` (A-012; labels `m2-mg*`, 1–8 ranks, stock and 60x76x90 meshes, $1 \times 1 \times p_z$ and, A-013, $p_x \times 1 \times p_z$ grids, `m2-mgxz*`): multigrid to $10^{-11}$ equals the FFT solution (on its own $x$-pencil grid when $p_x > 1$, compared by global index), residual, convergence factor per V(2,1) < 0.2 (the 1-rank factor on every layout), no all-to-alls and one reduction per cycle, warm start, fixed-cycle mode, and (A-015) layout independence: 2 fixed V- and W-cycles equal a 1-rank solve on `MPI_COMM_SELF` to $10^{-12}$; prints the time per solve of both solvers. Infrastructure: `tests/test_config.cpp` covers parsing, types, defaults, overrides and errors. `tests/test_core_mpi.cpp` (2 ranks) covers config broadcast, timer reduction, mismatch detection and rank-0 logging.

## Open questions
- Add an `MPI_Comm` split for node-local communicators when hybrid decomposition arrives?
