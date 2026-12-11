# Machine: <agent>-<name>

| Item | Value |
|---|---|
| owner / agent | |
| CPU model | |
| cores / threads | (e.g. 4P+4E cores, 12 threads) |
| P-core logical CPU ids | (`lscpu --extended`, MAXMHZ column) |
| E-core logical CPU ids | |
| caches (L2 per core, L3) | |
| RAM, channels, type | |
| OS, kernel | |
| compiler(s) | |
| MPI | |
| OpenFOAM | (`$WM_PROJECT_VERSION`, `WM_COMPILE_OPTION`) |
| GPU | (not used in Phase 1) |

## Pinning recipe
The exact `mpirun` flags or cpu-sets used for 1, 2, 4 and 8 ranks.

## Measured ceilings (run records)
| Test | Config | Result | Record |
|---|---|---|---|
| triad bandwidth | 1 rank | GB/s | runs/... |
| triad bandwidth | saturating | GB/s | |
| run-to-run noise | 10 repeats | % spread | |

## Notes
Thermal behaviour, governor, anything odd.
