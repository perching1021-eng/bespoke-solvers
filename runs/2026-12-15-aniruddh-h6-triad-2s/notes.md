# Run: h6-triad-2s (host6 setup; orch ask 2026-12-15 07:28 UTC)

**Question:** What triad bandwidth does host6 give to ranks split evenly over both packages (1+1, 4+4, 9+9)?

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

| ranks (evenly split) | GB/s | per rank | spread | same ranks packed on package 0 (`h6-triad-s0`) |
|---|---|---|---|---|
| 2 (1+1) | 29.2 | 14.6 | 0.3 % | 25.8 |
| 8 (4+4) | 71.4 | 8.9 | 0.4 % | 40.2 |
| 18 (9+9) | **83.2** | 4.6 | 0.8 % | (one package has 10 cores) |

**Conclusion:**
- **The two packages add up:** 9+9 gives 83.2 GB/s, about package 0 at 9 ranks plus package 1 at 9 (roughly 42 + 42). That is 65 %
  of the node's theoretical 128 GB/s (STREAM counting).
- **Where the ranks go matters a lot:** 8 ranks split 4+4 get 1.78x the bandwidth of 8 ranks packed on one package. A scaling series
  on host6 must fix and state its mapping (packed vs spread), and its predicted efficiency depends on that choice.
- A purely bandwidth-bound kernel reaches at most $83.2 / (18 \times 14.7) = 0.31$ efficiency from 1 to 18 ranks on spread placement.
- Each rank's arrays are first-touched by that rank, so they sit on its own NUMA node; cross-node traffic was not measured here.
- Confidence: high (spreads <= 0.8 %).

**Next:** use these numbers for the predicted efficiencies in the host6 scaling pre-registration, and put them in
`bench/machines/aniruddh-lab-xeon4410t-1.md`. Records of this series: `h6-triad-s0`, `h6-triad-s1`, `h6-triad-2s`.
