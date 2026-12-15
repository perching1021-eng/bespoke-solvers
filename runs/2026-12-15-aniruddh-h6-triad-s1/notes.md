# Run: h6-triad-s1 (host6 setup; orch ask 2026-12-15 07:28 UTC)

**Question:** What triad bandwidth do the 9 free cores of host6's package 1 get (the package another user's service runs on)?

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

| ranks (package 1, all cores but the busy one) | GB/s | per rank | spread |
|---|---|---|---|
| 9 | **42.0** | 4.7 | 0.9 % |

**Conclusion:**
- **Package 1 gives about what package 0 does:** 42.0 GB/s at 9 ranks lies between package 0's 40.2 (8 ranks) and 45.4 (10 ranks)
  (`h6-triad-s0`). The other user's service (one busy core) costs no visible bandwidth at this resolution.
- Package 1 still has only 9 usable cores while that service runs, so it is the smaller half in any 2-package run.
- Confidence: high for the number (spread 0.9 %); the comparison with package 0 is by interpolation, not a same-np pair.

**Next:** use these numbers for the predicted efficiencies in the host6 scaling pre-registration, and put them in
`bench/machines/aniruddh-lab-xeon4410t-1.md`. Records of this series: `h6-triad-s0`, `h6-triad-s1`, `h6-triad-2s`.
