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
Measured 2026-12-11/12 (T-008), governor `powersave`, `mpirun --bind-to core --map-by core` (ranks 0–3 land on P-cores 0–3).
Triad is `build/ch395 --mode triad`, 128 MB per array per rank, bytes counted the STREAM way ($3 \times 8$ B per element, no
write-allocate). Median of 5 runs. Details: the record's `notes.md`.

| Test | Config | Result | Spread | Record |
|---|---|---|---|---|
| triad bandwidth | 1 P-core | 23.4 GB/s | 2.7 % | `t008-triad` |
| triad bandwidth | 2 P-cores | 24.9 GB/s | 1.2 % | `t008-triad` |
| triad bandwidth | 3 P-cores | 29.6 GB/s | 1.7 % | `t008-triad` |
| triad bandwidth | 4 P-cores | **31.5 GB/s**: the useful machine limit | 1.4 % | `t008-triad` |
| triad bandwidth | 8 cores (P+E) | 24.6 GB/s: lower than 4 P (the equal split waits for the E-cores) | 3.3 % | `t008-triad` |
| triad bandwidth | 1 E-core | 20.4 GB/s | — | previous attempt's journal only (`git show c0d11ea:archive/sproj-2026-12/journal.md`, line 83), no record |
| run-to-run noise, ours | x4, np 1, 10 repeats | median 131.2 ms/step, stdev 0.6 %, spread 2.0 % (the start load was 1.79, left over from the triad run just before; see the record's notes) | — | `t008-noise-ours-x4` |
| run-to-run noise, pimpleFoam | x4, np 1, 10 repeats | median 0.406 s/step, stdev 1.8 % (0.7 % without the first repeat), spread 6.5 % (2.5 %) | — | `t008-noise-of-x4` |

- **One P-core already draws 74 % of the 4-core bandwidth**, and two draw 79 %. On this laptop, strong scaling of memory-bound
  codes flattens for that reason, not because of communication. For purely bandwidth-bound work, the efficiency from 1 to 4 ranks is
  capped near $31.5 / (4 \times 23.4) = 0.34$.
- The previous attempt's unrecorded values (23.6 / 33.3 / 25.5 GB/s at 1 / 4 / 8) agree to within 5 %.
- **Noise:** on an idle machine the median of 5 or more repeats is stable to about 1 %, but a single repeat can be 5 % off. In the
  pimpleFoam series, the first repeat was 5 % slow, for a reason not identified. That one repeat pushes the spread over the spec's
  5 % gate while the median moves by 0.03 %. Use at least 5 repeats, as the methodology requires. When a spread fails, look for a
  single slow outlier before suspecting the code.
- Both noise series ran under `powersave`. Repeat them with the `performance` governor, which needs the human.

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
