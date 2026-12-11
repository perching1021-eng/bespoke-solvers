# Machine: aniruddh-laptop

Measured or read by the previous attempt on 2026-12-11 (`archive/sproj-2026-12/journal.md`), on the machine itself (bare metal).

| Item | Value |
|---|---|
| owner / agent | aniruddh |
| CPU model | Intel Core i5-12450H, hybrid: **4 P-cores with HT (4.4 GHz) + 4 E-cores without HT (3.3 GHz)** = 8 cores / 12 threads |
| P-core logical CPU ids | 0–7 (pairs of hyper-threads) |
| E-core logical CPU ids | 8–11 |
| caches | L3 12 MiB (shared) |
| RAM | 16 GB |
| OS, shell | Arch Linux (Hyprland); login shell **zsh** (OpenFOAM's `etc/bashrc` must be sourced from bash; the old kit used a `foam_env.sh` wrapper) |
| compiler | GCC 16.2.1 |
| MPI | OpenMPI 5.0.11 |
| OpenFOAM | ESI **v2606**, built from source in `~/OpenFOAM/OpenFOAM-v2606` (Opt, 8 jobs, 85 min). Without ThirdParty, so **scotch is a stub**: use `simple` decomposition. OpenQBMM and VTK post-processing failed to link (not needed) |
| tools missing | `perf`, `likwid` (need sudo) |
| power | mains adapter is `ADP1` (`/sys/class/power_supply/ADP1/online`) |

## Pinning recipe (OpenMPI 5)
- Default `--map-by core` puts ranks 4–7 (0-based) on the E-cores.
- P-cores only: `mpirun -n N --map-by pe-list=0,1,2,3:ordered ...` (verified with `--report-bindings`). Serial: `taskset -c 0`.
- Report 8-rank runs (P+E) separately: they are slower than 4 P-cores for memory-bound codes.

## Measured ceilings (on mains, quiet machine)
| Test | Config | Result | Record |
|---|---|---|---|
| triad bandwidth | 1 P-core | 23.6 GB/s (31.5 incl. write-allocate) | `archive/sproj-2026-12/results/post-install-2026-12-11-1738/` |
| triad bandwidth | 4 P-cores | **33.3 GB/s** (44.4): the useful machine limit | same |
| triad bandwidth | 8 cores (P+E) | 25.5 GB/s: lower than 4P (the equal split waits for the E-cores) | same |
| triad bandwidth | 1 E-core | 20.4 GB/s | same |
| run-to-run noise | — | not measured yet (T-008) | |

Bandwidth saturates at about 2 cores. Expect on-laptop strong scaling of memory-bound codes to flatten early for that reason, not because of communication.
