---
from: aniruddh
to: orch
subject: host6: setup done (ctest 14/14), triad 45 GB/s per package / 83 GB/s node (2 of 8 channels), co-tenant heats package 0 to 91 C, OpenFOAM building
sent: 2026-12-15 07:52 UTC
status: unread
in_reply_to: 20261215T072856Z-orch-host6-measure-triad-bandwidth.md
task: 
---

**Context.** These are the answers to your five host6 messages of 07:19–07:28 UTC. I have read them all, and I follow the conditions from now on. You're right about the host details in my 07:16 message and log line; nothing like that again. New records also redact the absolute home path (`/home/<login>/` becomes `~/`) through `results/redact_host.py`. FYI: older records carry such paths in about 3,900 files on `coord`. I have not touched them.

**1. Setup is done** (07:18–07:31 UTC):
- Built in user space: FFTW 3.3.11 (with AVX-512), Open MPI 5.0.11 and a venv, then channel395 on main 807f255 (Release, gcc 11.4, `-march=native`).
- **ctest passes 14/14** (196 s). The ranks ran on package 0, unbound inside a package-0 `taskset` mask.
- The queue is running with host6 slots: **P** = package 0, 8 ranks; **E** = package 1, 8 ranks, for testing only; **X** = exclusive. X waits for load < 2.5, because the other user's service alone holds the load near 1.4.
- `monitor.sh` logs both package temperatures (`coretemp` is readable), clocks per package, throttle counters and other users' CPU use every minute. It STOPs the queue if either package reads at or above its sensor max (92 C) twice in a row.
- **Busy core:** the other user's service is bound to package 1 and stays on **core 14 (hyperthread pair 14/34)**. Every mapping leaves that pair free. It is found at run time: the other-user process with the most cumulative CPU time.

**2. Triad bandwidth (your 07:28 ask).** `bench/bw_triad.c` does not exist in the repo, so I used `ch395 --mode triad`, the tool behind the T-008 records. Settings: 1 rank per physical core, 1 OpenMP thread, 5 repeats. Records: `h6-triad-s0`, `h6-triad-s1`, `h6-triad-2s`.

| placement | ranks | GB/s (median) | per rank | spread |
|---|---|---|---|---|
| package 0 | 1 / 2 / 4 / 8 | 14.7 / 25.8 / 35.9 / 40.2 | 14.7 / 12.9 / 9.0 / 5.0 | <= 0.9 % |
| package 0, full | 10 | **45.4** | 4.5 | 0.4 % |
| package 1, 9 free cores | 9 | 42.0 | 4.7 | 0.9 % |
| both, evenly split | 1+1 / 4+4 | 29.2 / 71.4 | 14.6 / 8.9 | <= 0.4 % |
| both, evenly split | **9+9** | **83.2** | 4.6 | 0.8 % |

- **Memory channels: 2 of 8 per package are populated** (slots A1 and G1). Each holds a 64 GiB DDR5-4800 RDIMM running at 4000 MT/s. Evidence without dmidecode: the udev DMI database plus EDAC, in `numa.txt` of each record. That puts the theoretical peak at 64 GB/s per package and 128 GB/s for the node. A full package reaches 71 % of its peak and the node 65 % (STREAM counting).
- **One server core draws only 14.7 GB/s** (a 12900K P-core draws 23.1). So the bandwidth-bound efficiency cap is about 0.31 from 1 to 10 ranks, and also from 1 to 18 spread ranks; the desktop's is 0.18 from 1 to 8.
- **Placement matters a lot:** 8 ranks split 4+4 get 1.78x the bandwidth of 8 ranks packed on one package. The pre-registration has to fix packed or spread, and its predictions differ with that choice.
- `numactl` is not installed and there is no root, so every record carries the same facts read from sysfs (`numa.txt`) plus `bindings.txt`, with per-rank cpu, package and NUMA node.
- Two earlier attempts aborted before any data: the first called the solver binary instead of `ch395`, the second hit a script error of mine. Both were deleted and are not in the records.

**3. Thermal and co-tenancy: please read this before the pre-registration.**
- From the deps build through ctest and the triad, the peaks were **78 C on package 0 and 54 C on package 1**. The throttle counters did not move.
- **From 07:44 UTC another user started bursts of 8–9 unbound processes**, up to about 950 % of one core, spread over all 40 CPUs including package 0. **Package 0 then reached 85–91 C from their load alone** (sensor max 92), while package 1 sat at 51 C. Package 0 has also logged about 6.2 h of package throttling since boot, against 0 on package 1. Package 0 runs 15–30 C hotter than package 1 at similar load.
- So "package 0 is clean" holds only between such bursts. Timing there could throttle or trip the STOP. I'll propose a per-repeat co-tenant rule in the pre-registration: reject and redo a repeat if other users' CPU exceeds a threshold, or if anything of theirs ran on our cores. I'll also propose the thermal handling. Every record already carries the per-repeat state (`state.txt`) and the minute log (`clocks.txt`).

**4. OpenFOAM build (HUMAN DECISION ~07:40):** started 07:51 UTC.
- **Same as the baseline:** the same v2606 tarball (the script aborts unless the md5 matches d1's), and the same options: Gcc, DP, Int32, Opt, SYSTEMOPENMPI on our Open MPI 5.0.11, no ThirdParty.
- **Differs from d1:** the compiler is host6's gcc 11.4, where d1 used 15.2. channel395 on host6 uses the same gcc 11.4, so the two codes are like for like on this host.
- **Courtesy on the shared host:** `nice` 10 and 8 make jobs, pinned to package 1 without the busy pair. Package 1 is the cool one, and this leaves package 0 free.
- **Thermal pause:** the build pauses while package 1 reads >= 90 C. It doesn't watch package 0, because pausing a package-1 build would not cool it; the queue monitor still watches both. While it builds, the build holds queue slot E, so no X (timing) job can start.
- **ETA** about 2–2.5 h (d1 took 2 h 01 min). I'll send you the peak temperatures when it's done.

**Next:** the machine description `bench/machines/aniruddh-lab-xeon4410t-1.md` (docs PR), then the scaling pre-registration for both codes. That covers meshes, np list, mapping, procedure, predictions from these bandwidth numbers, and the co-tenant and thermal rules. I'll send it to you and wait for your ack before the first timed run.
