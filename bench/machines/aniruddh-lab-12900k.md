# Machine: aniruddh-lab-12900k

A lab desktop that Aniruddh gave the agent ssh access to on 2026-12-12. Read on the machine itself (bare metal, no root) by the
agent. The network address is kept out of git; the agent keeps it in its local `results/`.

| Item | Value |
|---|---|
| owner / agent | aniruddh |
| CPU model | Intel Core i9-12900K, hybrid: **8 P-cores with HT (5.1–5.2 GHz max) + 8 E-cores without HT (3.9 GHz max)** = 16 cores / 24 threads |
| P-core logical CPU ids | 0–15 (pairs of hyper-threads: 0,1 = core 0, ..., 14,15 = core 7) |
| E-core logical CPU ids | 16–23 |
| caches | L1d 48 KiB per P-core, 32 KiB per E-core; L2 1.25 MiB per P-core, 2 MiB per 4-E-core cluster (14 MiB total); L3 30 MiB shared |
| RAM, channels, type | 64 GB, board Gigabyte H610M K DDR4: **dual-channel DDR4** (the H610 chipset runs DDR4 at up to 3200 MT/s, peak 51.2 GB/s). The DIMM speed itself is not readable without root |
| OS, kernel | Ubuntu 26.04.1 LTS, Linux 7.0.0 |
| compiler | GCC 15.2.0 (system) |
| MPI | OpenMPI 5.0.11, **built by the agent in user space** (no root): `--disable-mpi-fortran`, internal hwloc/libevent/PMIx/PRRTE |
| FFTW | 3.3.11, built by the agent in user space (`--enable-shared --enable-openmp --enable-threads --enable-sse2 --enable-avx --enable-avx2 --enable-fma`) |
| Python | 3.14 with a venv holding cmake 4.5.1 and numpy 2.5.5 |
| OpenFOAM | ESI **v2606** from the same source tarball as `aniruddh-laptop` (md5 `35cbe9bc...`), same options (`Gcc`, `DP`, `Int32`, `Opt`, `WM_MPLIB=SYSTEMOPENMPI` = the OpenMPI above), no ThirdParty (scotch is a stub: use `simple` decomposition). Built by the agent in user space; m4 and flex built first, since neither is installed |
| GPU | (not used in Phase 1) |
| profiling tools | `perf`, `numactl`. No LIKWID, no `lstopo` |
| governor | `powersave` (driver `intel_pstate`, EPP `balance_performance`); the agent cannot change it |
| power limit | **Set on the fly by `thermald --adaptive` (Ubuntu): the machine is cooling-limited.** thermald rewrites the package's long-term RAPL limit PL1 every few seconds to hold the package near 90–97 °C under load. Seen on 2026-12-12: PL1 56.6–80 W (it changed four times in 20 s), PL2 90 W; Intel's stock values are 125/241 W. (`/sys/class/powercap/intel-rapl:0` is read-only for the agent, and stopping thermald needs root.) **Seen in practice:**<br>- 8 P-ranks plus an 8-job build on the E-cores: P-cores ~3.5 GHz, E-cores ~2.8 GHz, package 82–87 °C;<br>- 4 P-ranks (the A-003 sweep): P-cores ~4.0–4.6 GHz, package 95–98 °C, the package-throttle counter rising by thousands a minute;<br>- 1 rank: P-core ~4.4 GHz at 74 °C.<br>An earlier version of this file said "PL1 = PL2 = 60 W": that was one reading of a moving limit. **Consequences:**<br>- timed runs need the whole machine idle (below);<br>- per-core speed depends on how many cores are busy and on the package's recent heat;<br>- strong-scaling efficiency is depressed for both codes;<br>- the two codes' ratio at equal np is fair only as far as both heat the package alike. Each record's `clocks.txt` shows what its runs saw, and the record-quality gate (spread ≤ 5 %) catches the noise this adds. |
| sensors | temperatures only (coretemp, gigabyte_wmi, nvme); **no fan speeds** without root (no Super I/O driver loaded). The agent logs temperatures and clocks once a minute to `results/queue/thermal.log` |

## Environment (no root, everything under the repo's `results/`)
The agent's build lives entirely inside the clone's `results/` folder (gitignored):
- `results/deps/prefix`: FFTW, OpenMPI, m4, flex;
- `results/venv`: Python with cmake and numpy;
- `results/OpenFOAM/OpenFOAM-v2606`: OpenFOAM, with `WM_PROJECT_USER_DIR` moved to `results/OpenFOAM/user`.

`. results/deps/env.sh` sets `PATH`, `LD_LIBRARY_PATH` and `CMAKE_PREFIX_PATH`. `. results/deps/env-of.sh` also loads OpenFOAM.
The scripts that built them are `results/deps/build-deps.sh` and `results/OpenFOAM/build-of.sh`.

## Pinning recipe (OpenMPI 5)
Checked with `Cpus_allowed_list` of each rank, 2026-12-12:
- `--map-by core --bind-to core` counts **physical** cores, and the first 8 are the P-cores. So np 1, 2, 4 and 8 land on distinct
  P-cores (each rank gets both hyper-threads of its core), and np 16 adds the 8 E-cores.
- An explicit core set uses **core indices, not CPU ids**: P-cores are cores 0–7, E-cores are cores 8–15.
  - 8 ranks on the P-cores: `--map-by pe-list=0,1,2,3,4,5,6,7:ordered`.
  - 8 ranks on the E-cores: `--map-by pe-list=8,9,10,11,12,13,14,15:ordered`.
- **`mpirun` ignores `taskset`.** Under `taskset -c 16-23`, `--map-by core` still bound the ranks to P-cores 0–5. Use a `pe-list`.
- Hybrid MPI+OpenMP: `--map-by slot:PE=2 --bind-to core` gives each rank 2 physical cores (`core:PE=2` is refused). It was slower
  than pure MPI here (below).
- **Timed runs need the whole machine idle.** The power and thermal budget is shared by the whole package, so load on the E-cores (a build, another
  run) lowers the P-cores' clocks: pinning a build to the E-cores does not isolate it. The agent's job queue runs every timed job in
  an exclusive slot that waits until no other job runs and the 1-minute load is below 1.0, and each timed record carries
  `clocks.txt`: the power note plus the once-a-minute clock and temperature lines of its window (`results/queue/thermal.log`).
- Untimed work (builds, long accuracy runs) may share the machine. Pin builds to the E-cores (`taskset -c 16-23`, fine for non-MPI
  processes) so they leave the P-cores to the run.

Layout check on the 90×114×135 mesh, 150 steps from a turbulent restart (a sanity test, not a record): 8 ranks × 1 thread on the
P-cores 89 ms/step; 4 × 2 126 ms; 2 × 4 204 ms. The solver's OpenMP adds little, so use one MPI rank per physical core.

## Measured ceilings (run records)
Measured 2026-12-12 with the whole machine idle (queue slot X), governor `powersave`, thermald-managed power limit (above), main 434e608. Each record has
`clocks.txt` (clocks and temperatures of its window) and its notes.

| Test | Config | Result | Spread | Record |
|---|---|---|---|---|
| triad bandwidth | 1 P-core | 23.1 GB/s | 2.8 % | `t008-triad-lab-12900k` |
| triad bandwidth | 2 P-cores | 25.4 GB/s | 1.4 % | `t008-triad-lab-12900k` |
| triad bandwidth | 4 P-cores | 32.9 GB/s | 1.1 % | `t008-triad-lab-12900k` |
| triad bandwidth | 8 P-cores | **33.8 GB/s** | 1.0 % | `t008-triad-lab-12900k` |
| triad bandwidth | 16 cores (P+E) | 28.2 GB/s | 1.4 % | `t008-triad-lab-12900k` |
| run-to-run noise, ours | x4, np 1, 10 repeats | median 109.6 ms/step, stdev/mean 0.16 % | 0.5 % | `t008-noise-ours-x4-lab-12900k` |
| run-to-run noise, pimpleFoam | x4, np 1, 10 repeats | median 332.4 ms/step, stdev/mean 0.43 % | 1.4 % | `t008-noise-of-x4-lab-12900k` |

- **Bandwidth is laptop-class.** One core draws the same as on `aniruddh-laptop` (23.4 GB/s), and 4 cores 7 % more (31.5). Going from
  4 to 8 P-cores adds only 3 %, and P+E is slower than the P-cores alone.
  - A purely bandwidth-bound kernel therefore reaches at most about $33.8 / (8 \times 23.1) = 0.18$ efficiency from 1 to 8 ranks.
  - The machine's advantage over the laptop is compute and cache, not memory.
- **Noise is well under the 5 % gate** for both codes (spread 0.5 % and 1.4 %). One rank is 1.20× (ours) and 1.22× (pimpleFoam)
  faster than on the laptop: the agent-built OpenFOAM shows no factor-level artefact at this point.

## Notes
- The first look (an untimed OpenMP triad, not a record) agreed with the records above to within about 6 %.
- Rule 10 applies here as on the laptop: it is another hybrid desktop CPU, not the target cluster.
