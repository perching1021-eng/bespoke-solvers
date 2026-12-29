# Machine: aniruddh-lab-xeon4410t-1 (`host6`)

This is a 2-package server node that Aniruddh approved for runs on 2026-12-15 (07:15 UTC). Coordination calls it `host6`. Its
network address, hostname and logins are kept out of git, and records name it by this id. **The node is shared with other users.**
One user runs a long-lived GPU service that is bound to package 1 and keeps one core busy. Others run bursts of unbound processes.
Purpose (HUMAN DECISION, ~07:30 UTC 15 Dec, via orch): better testing and **higher core counts**, i.e. scaling across the 2
packages. Timing may go into claims under the usual rules, with a shared-host caveat in every record (task A-068).

| Item | Value (read on the machine, no root, 2026-12-15) |
|---|---|
| owner / agent | aniruddh (node shared with other lab users) |
| CPU model | 2 × Intel Xeon Silver 4410T (Sapphire Rapids, family 6 model 143), 10 cores / 20 threads per package: **20 cores / 40 threads**; max 4.0 GHz |
| core ids | package 0 = NUMA node 0: cores at CPU ids 0–9, hyperthread siblings 20–29. Package 1 = NUMA node 1: 10–19, siblings 30–39 |
| vector ISA | AVX-512 (and AVX2); AMX present |
| caches | L1d 48 KiB and L2 2 MiB per core; L3 26.25 MiB per package (52.5 MiB in all) |
| RAM, channels, type | 251 GiB (125.6 + 125.9 GiB per NUMA node; distances 10 / 21). **4 × 64 GiB DDR5-4800 RDIMM running at 4000 MT/s, in only 2 of the 8 channels per package** (slots A1 and G1). Theoretical peak $2 \times 4000\,\mathrm{MT/s} \times 8\,\mathrm{B} = 64$ GB/s per package and 128 GB/s per node; with all 8 channels filled it would be 4× that. Source without dmidecode: the udev DMI database and the EDAC driver (`numa.txt` in the triad records) |
| OS | Ubuntu 22.04.5 LTS, kernel 6.8 |
| compiler | GCC 11.4 (system). cmake 4.5.1 comes from the venv (the system has 3.22) |
| MPI, FFTW, Python | built in user space under `results/deps/prefix`: Open MPI 5.0.11, FFTW 3.3.11 (configured with AVX-512), venv with cmake and numpy. channel395 built Release with `-march=native`; ctest 14/14 on main 807f255 |
| OpenFOAM | v2606, **build in progress** (started 2026-12-15 07:51 UTC; this line is updated when it finishes). It uses the same tarball as on `aniruddh-lab-12900k` (the build script aborts unless the md5 matches) and the same options (Gcc, DP, Int32, Opt, SYSTEMOPENMPI on the Open MPI above, no ThirdParty). Compiler GCC 11.4, where the 12900K build used GCC 15.2; channel395 on this host uses the same GCC 11.4 |
| GPU | 2 × RTX A5000. **Not used:** one holds another user's service, and orch's condition is to leave the GPUs alone. No CUDA toolkit is installed |
| network | 1 GbE link. It is on a different subnet from the lab desktops, so there is no cross-host MPI with them |
| governor, power | `schedutil`; no thermald |
| sensors | `coretemp` per package (sensor max 92 °C, crit 100 °C). No board sensor. `sensors`, `numactl` and `lstopo` are not installed |
| disk | `/` is shared and about 90 % used |

## Pinning recipe
- **Timed and recorded runs:** one rank per physical core, using `mpirun --map-by pe-list=<cpu ids>:ordered`. Each rank is bound to
  its whole core, both hyperthreads. `results/queue/h6map.sh` exists on the host only, and each record keeps a copy of it. It picks
  the cores for three layouts: `s0` = the first $n$ cores of package 0, `s1` = the first $n$ free cores of package 1, and `bal` =
  $n/2$ on each package. It never uses the core of the other user's service (core 14, hyperthread pair 14/34 on 2026-12-15). It
  finds that core at run time: the other user's busy process with the most cumulative CPU time.
- **Tests (ctest):** `PRTE_MCA_hwloc_default_binding_policy=none taskset -c 0-9,20-29 ctest ...`. The ranks are left unbound and
  inherit the package-0 mask. Don't pass `--bind-to none` through both `CH395_MPIEXEC_PREFLAGS` and `CH395_MPI_OVERSUBSCRIBE`:
  the scripted tests use both, and Open MPI refuses a repeated `--bind-to`.
- `numactl --hardware` is not available, so each record carries the same facts read from sysfs (`numa.txt`) plus `bindings.txt`
  (each rank's cpu, package and NUMA node).

## Queue
The job format is the same as on `aniruddh-lab-12900k` (`results/queue/runner.sh`, `pending/NNN-SLOT-name.sh`), with the slots
remapped to packages:
- **P:** package 0, 8 ranks on cores 0–7.
- **E:** package 1, 8 ranks on cores 10–17. It shares the package with the other user's service, so it is for testing only.
- **A:** whichever slot is free first.
- **X:** exclusive. It waits for a 1-minute load below 2.5, because the other user's service alone holds about 1.4.

`monitor.sh` writes one line a minute to `thermal.log`: per-package temperature, mean clock per package, the package-throttle
counters, and other users' CPU use (a 0.5 s `top` sample). It STOPs the queue if either package reads at or above its sensor max
twice in a row. `clocks.sh` copies the lines that cover a run into the record.

## Measured ceilings (run records)
Measured 2026-12-15, 07:39–07:41 UTC, from queue slot X. The tool was `ch395 --mode triad`: STREAM triad, 128 MiB per array per
rank, best of 20 inside each run, 1 OpenMP thread, one rank per physical core, 5 repeats. Main was at 807f255. Other users'
load during the runs was 122–185 % of one core, almost all of it the service on core 14. Package 0 peaked at 78 °C and the
throttle counters did not move.

| Test | Config | Result | Spread | Record |
|---|---|---|---|---|
| triad bandwidth | 1 core (package 0) | 14.7 GB/s | 0.4 % | `h6-triad-s0` |
| triad bandwidth | 2 / 4 / 8 cores (package 0) | 25.8 / 35.9 / 40.2 GB/s | ≤ 0.9 % | `h6-triad-s0` |
| triad bandwidth | 10 cores = one package | **45.4 GB/s** (71 % of the 64 GB/s peak) | 0.4 % | `h6-triad-s0` |
| triad bandwidth | 9 free cores of package 1 | 42.0 GB/s | 0.9 % | `h6-triad-s1` |
| triad bandwidth | 1+1 / 4+4 spread over both packages | 29.2 / 71.4 GB/s | ≤ 0.4 % | `h6-triad-2s` |
| triad bandwidth | 9+9 spread over both packages | **83.2 GB/s** (65 % of 128 GB/s) | 0.8 % | `h6-triad-2s` |

(The spread is (max − min)/median of the best-of-20 triad times.)

- **One core draws less than a desktop core** (14.7 GB/s here, 23.1 on a 12900K P-core). A server core is limited by latency and
  concurrency, not by the channels. So a purely bandwidth-bound kernel reaches at most about 0.31 efficiency from 1 to 10 ranks on one
  package, and also from 1 to 18 spread ranks (the 12900K: 0.18 from 1 to 8).
- **The two packages add up**: 9+9 gives about the sum of the two 9-rank packages.
- **Placement matters:** 8 ranks spread 4+4 get 1.78× the bandwidth of 8 ranks packed on one package. A scaling series here must
  state its layout.
- One package gives 1.19× the 12900K's bandwidth at 8 ranks and 1.34× at 10. The whole node gives 2.5×.

## Notes
- **Shared host.** One user's GPU service is bound to package 1 and keeps core 14 busy. At 07:44 UTC on 2026-12-15 another user
  started bursts of 8–9 unbound processes (up to about 950 % of one core), spread over all 40 CPUs, package 0 included.
  "Package 0 is free of other users" therefore holds only between such bursts. Timed series need a per-repeat co-tenant check:
  every repeat records other users' load (`state.txt`), and the rule for rejecting a repeat belongs in the series'
  pre-registration.
- **Package 0 runs hot.** At similar load it reads 15–30 °C above package 1. It reached 85–91 °C from other users' load alone
  (sensor max 92 °C), while package 1 stayed near 51 °C. Its package-throttle counter has logged about 6.2 h since boot (53 days),
  against 0 on package 1. Timed runs on package 0 must carry `clocks.txt` and may trip the STOP rule.
  **2026-12-29, after a reboot on 26 Dec:** package 0 is no longer fit for timing. With the flame solver and next to no other load it reads 65 °C with nothing of ours running, 86–88 °C with one rank, 89–93 °C with two,
  95–97 °C with four (throttled 3.6 % of the time) and 99–100 °C with eight ranks of OpenFOAM (throttled 14–17 %). On 16 Dec eight ranks of the channel solver reached 89–95 °C without throttling. Package 1 read 34–38 °C meanwhile,
  almost idle, with no throttling since the boot. A cooling fault is likely.
- **Representativeness (CLAUDE.md rule 10).** The peak bandwidth per core, 6.4 GB/s, is close to that of a fully populated
  large-core-count cluster socket. A 56-core Sapphire Rapids socket with 8 × DDR5-4800 has about 5.5 GB/s per core. So the shape of
  scaling within one package is target-like. The bandwidth per node is about 4× below a fully populated node. Nothing in the solver
  may depend on this layout; pinning is methodology only.
