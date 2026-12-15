# Run: h6-triad-s0 (host6 setup; orch ask 2026-12-15 07:28 UTC)

**Question:** What triad bandwidth does host6 give to 1-10 ranks on one package (one NUMA node, 2 of 8 DDR5-4000 channels)?

**Setup:**
- `ch395 --mode triad` (`core/triad.cpp`): STREAM triad, 128 MiB per array per rank, best of 20 inside each run, 1 OpenMP thread
  per rank (`omp_threads` = 1 in every `run.json`). Bytes are counted the STREAM way ($3 \times 8$ B per element), as in T-008.
- One rank per physical core, bound to the core with `mpirun --map-by pe-list=<cores>:ordered` (`results/queue/h6map.sh`, copied
  here). The core that another user's service keeps busy (core 14, hyperthread pair 14/34, found at run time) is never used.
  The exact cores of each point are in `bindings.txt`. NUMA layout and the populated DIMMs are in `numa.txt` (from sysfs,
  udev DMI and EDAC: `numactl` is not installed on host6 and there is no root).
- 5 repeats per point. Queue slot X (no other job of ours running); host6 is SHARED.
- **Other users' load during the runs:** 122-185 % of one core (0.5 s `top` samples before each repeat, `state.txt`), almost all of
  it the other user's service on core 14 of package 1. No other user's process was bound to package 0.
- **Thermal:** package temperature from `coretemp` (readable). Peak 78 C on package 0 and 54 C on package 1 (sensor max 92 C,
  crit 100 C); the package-throttle counters did not move (`clocks.txt`). The watchdog (STOP at the sensor max, twice in a row)
  was armed.
- Build: main 807f255 (clean), Release, gcc 11.4, `-march=native`, Open MPI 5.0.11 built in user space. Governor `schedutil`.
- The record's hostname and paths are redacted to the machine id (`results/redact_host.py`).

**Result:**

| ranks (package 0) | GB/s | per rank | spread | lab 12900K (`t008-triad-lab-12900k`) |
|---|---|---|---|---|
| 1 | 14.7 | 14.7 | 0.4 % | 23.1 |
| 2 | 25.8 | 12.9 | 0.5 % | 25.4 |
| 4 | 35.9 | 9.0 | 0.9 % | 32.9 |
| 8 | 40.2 | 5.0 | 0.2 % | **33.8** (8 P-cores) |
| 10 | **45.4** | 4.5 | 0.4 % | (no 10 cores) |

(GB/s from the median of the 5 repeats; spread = (max - min)/median of the best-of-20 times.)

**Conclusion:**
- **One package saturates at about 45 GB/s, 71 % of the theoretical 64 GB/s** (2 channels x 4000 MT/s x 8 B; STREAM counting).
  If the stores also read their lines (write-allocate), the bus carries 4/3 of that, about 95 % of peak (an assumption, not measured).
- **One core draws only 14.7 GB/s** (a 12900K P-core draws 23.1): a single server core is limited by latency and concurrency, not
  by the channels. So per-rank bandwidth falls more slowly with rank count than on the desktop.
- A purely bandwidth-bound kernel reaches at most $45.4 / (10 \times 14.7) = 0.31$ efficiency from 1 to 10 ranks on one package
  (desktop, 1 to 8 ranks: 0.18). The package gives 1.19x the desktop at 8 ranks and 1.34x at 10.
- Confidence: high (spreads <= 0.9 %).

**Next:** use these numbers for the predicted efficiencies in the host6 scaling pre-registration, and put them in
`bench/machines/aniruddh-lab-xeon4410t-1.md`. Records of this series: `h6-triad-s0`, `h6-triad-s1`, `h6-triad-2s`.
