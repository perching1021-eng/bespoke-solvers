# Module: core

**Status:** implemented (bootstrap) · **Task:** bootstrap · **ADR:** ADR-0002

## Purpose
The infrastructure every other module uses: the run environment (MPI + OpenMP init, command line),
configuration, logging, phase timers, the `run.json` report, and a STREAM-triad bandwidth benchmark.

## Interface
| Header | What |
|---|---|
| `env.hpp` | `Env` (comm, rank, size, threads, `cfg`, `log`, `timers`, `metrics`, `info`); `init()`/`finalize()` are collective; `fatal(env, msg)` aborts all ranks |
| `config.hpp` | `cfg.get<T>("section.key", default)`, `cfg.require<T>(key)`; rank 0 reads the file and broadcasts it; every value used is recorded for `run.json` |
| `log.hpp` | `env.log.info("fmt %d", x)` (printf-style, format-checked); rank 0 only unless `run.log_all_ranks = true`; also writes `<out>/log.txt` |
| `timer.hpp` | `int id = timers.id("poisson")` once, then `auto s = timers.scope(id);` in the loop (no allocation); `reduce()` gives min/mean/max over ranks |
| `report.hpp` | writes `<out>/run.json` (schema in `docs/performance-methodology.md` §6–7) |
| `triad.hpp` | `--mode triad`: memory bandwidth, MPI × OpenMP (T-008) |

Command line: `ch395 [-c config.ini] [--set section.key=value]... [--out DIR] [--mode info|triad]`.

## Performance notes
Timers use `MPI_Wtime` with id-based start/stop (no allocation or lookup in the hot path). Don't put timers inside innermost loops.

## Tests
`tests/test_config.cpp` covers parsing, types, defaults, overrides and errors. `tests/test_core_mpi.cpp` (2 ranks) covers config broadcast, timer reduction, mismatch detection and rank-0 logging.

## Open questions
- Add an `MPI_Comm` split for node-local communicators when hybrid decomposition arrives?
