# Machine: aniruddh-laptop

Measured or read by the previous attempt on 2026-12-11 (journal: `git show c0d11ea:archive/sproj-2026-12/journal.md`), on the machine itself (bare metal).
Re-checked on 2026-12-11 as the agent's Linux user `bespoke` (T-001): `cmake` Release build and `ctest` (6/6) pass, and the OpenFOAM
`icoFoam/cavity` tutorial runs to the end.

| Item | Value |
|---|---|
| owner / agent | aniruddh |
| CPU model | Intel Core i5-12450H, hybrid: **4 P-cores with HT (4.4 GHz) + 4 E-cores without HT (3.3 GHz)** = 8 cores / 12 threads |
| P-core logical CPU ids | 0–7 (pairs of hyper-threads) |
| E-core logical CPU ids | 8–11 |
| caches | L3 12 MiB (shared) |
| RAM | 16 GB |
| OS, kernel, shell | Arch Linux (Hyprland), kernel 7.3.7. The human's login shell is **zsh**. The agent user `bespoke` uses bash and has no sudo |
| compiler | GCC 16.2.1 |
| MPI | OpenMPI 5.0.11 |
| OpenFOAM | ESI **v2606** (`WM_COMPILE_OPTION=Opt`, `WM_MPLIB=SYSTEMOPENMPI`), built from source (8 jobs, 85 min) and installed in the agent user's home: `FOAM_BASHRC=/home/bespoke/OpenFOAM/OpenFOAM-v2606/etc/bashrc` (exported in that user's `~/.bashrc`, which `run_agent.sh` reads). Without ThirdParty, so **scotch is a stub**: use `simple` decomposition. OpenQBMM and VTK post-processing failed to link (not needed). v2606 has no `foamVersion`: read `$WM_PROJECT_VERSION` |
| profiling tools | `perf` 7.3.8, LIKWID 5.5.1, hwloc 2.16 (`lstopo`), `numactl`. See *Profiling* below for what works |
| power | mains adapter is `ADP1` (`/sys/class/power_supply/ADP1/online`) |

## Pinning recipe (OpenMPI 5)
- Default `--map-by core` puts ranks 4–7 (0-based) on the E-cores.
- P-cores only: `mpirun -n N --map-by pe-list=0,1,2,3:ordered ...` (verified with `--report-bindings`). Serial: `taskset -c 0`.
- Report 8-rank runs (P+E) separately: they are slower than 4 P-cores for memory-bound codes.

## Measured ceilings (on mains, quiet machine)
| Test | Config | Result | Record |
|---|---|---|---|
| triad bandwidth | 1 P-core | 23.6 GB/s (31.5 incl. write-allocate) | previous attempt's journal, line 83 (`git show c0d11ea:archive/sproj-2026-12/journal.md`). Its raw output was never committed, so there is no run record (re-measure: T-008) |
| triad bandwidth | 4 P-cores | **33.3 GB/s** (44.4): the useful machine limit | same |
| triad bandwidth | 8 cores (P+E) | 25.5 GB/s: lower than 4P (the equal split waits for the E-cores) | same |
| triad bandwidth | 1 E-core | 20.4 GB/s | same |
| run-to-run noise | — | not measured yet (T-008) | |

Bandwidth saturates at about 2 cores. Expect on-laptop strong scaling of memory-bound codes to flatten early for that reason, not because of communication.

## Profiling (checked 2026-12-11)
- **`perf`** counts user-space events of your own processes (`kernel.perf_event_paranoid = 2`). The PMU is hybrid, so each event
  comes twice, `cpu_core/...` (P) and `cpu_atom/...` (E), and only the one for the core type the process ran on counts. Pin first:
  `taskset -c 0 perf stat -e cycles,instructions ./prog`.
- **DRAM traffic** (`uncore_imc_free_running/data_read/`, `.../data_write/`) is listed but needs system-wide access, which
  `perf_event_paranoid = 2` refuses. It needs `perf_event_paranoid <= 0` (a sudo change by the human).
- **LIKWID 5.5.1:** `likwid-topology`, `likwid-pin` and `likwid-bench` work. `likwid-perfctr` does **not**: it reports `CPU type: nil`
  for family 6 model 154 (Alder Lake) and has no performance groups for it. Use `perf` for hardware counters.

## Machine state for benchmarks
- The CPU frequency governor is `powersave` with energy preference `balance_performance`. `power-profiles-daemon` is masked, and the agent user can't change
  either setting (no sudo). Ask the human to set the `performance` governor before a benchmark series (`docs/performance-methodology.md` §2).
- The human's desktop session (browser, a VM) can hold the 1-minute load above 1 while the agent runs. The headless prompt
  then defers benchmarks (`tools/headless/PROMPT.md`, *Hard limits*). Check `/proc/loadavg` before you time anything.
