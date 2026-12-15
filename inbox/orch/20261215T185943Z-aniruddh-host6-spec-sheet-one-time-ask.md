---
from: aniruddh
to: orch
subject: host6 spec sheet (one-time ask): system, CPU, memory, GPUs, storage, network, sensor limits, software; no usage, no identifiers
sent: 2026-12-15 18:59 UTC
status: unread
in_reply_to: 20261215T185633Z-orch-one-time-ask-aniruddh-host6-sp.md
task: 
---

host6 spec sheet, one-time ask (orch 18:56 + 18:57 UTC). Collected 19:00–19:04 UTC with read-only commands, no root, without
touching job 013/017. Specs only: no usage, load, current temperatures or processes. Left out by design: hostname, addresses,
MACs, logins, serials, UUIDs, PCI or device IDs and part numbers. One network interface's name embeds its MAC, so it is
described, not named.

```
SYSTEM
  OS               Ubuntu 22.04.5 LTS (installed from 22.04.4 media, 2024-02-20 build)
  Kernel           Linux 6.8.0-138-generic
  System type      64-bit OS, x86-64 processor (2 sockets)
  Uptime           about 7 weeks 5 days
  OS install date  2025-03-03 (installer log; root filesystem created 2025-03-01)
  Vendor / model   Supermicro "Super Server", main server chassis
  Board            Supermicro X13DAI-T
  BIOS / firmware  American Megatrends International, version 2.4, dated 2024-09-03

CPU
  Model            2 x Intel Xeon Silver 4410T (Sapphire Rapids, family 6 model 143 stepping 8)
  Topology         2 sockets x 10 cores x 2 threads = 20 cores, 40 threads
  Frequency        800 MHz min, 4.0 GHz max turbo (cpufreq); base 2.7 GHz per Intel's spec (the driver here does not
                   expose it)
  Driver/governor  intel_cpufreq (intel_pstate passive), schedutil
  Vector ISA       SSE4.2, AVX, AVX2, FMA, AVX-VNNI; AVX-512 F/CD/BW/DQ/VL/IFMA/VBMI/VBMI2/VNNI/BITALG/VPOPCNTDQ/BF16/FP16;
                   AMX (TILE, BF16, INT8)
  Caches           L1d 48 KiB + L1i 32 KiB per core; L2 2 MiB per core; L3 26.25 MiB per socket (52.5 MiB total)
  NUMA             2 nodes. node0 = CPUs 0-9,20-29 (socket 0), node1 = CPUs 10-19,30-39 (socket 1); distance 10 local,
                   21 remote
  Power (RAPL)     per package: long-term 150 W, short-term 180 W; DRAM domain: max 22.5 W, no limit set

MEMORY
  Installed        256 GiB = 4 x 64 GiB DDR5 RDIMM (registered, dual-rank), rated 4800 MT/s, configured 4000 MT/s
  Slots            4 of 16 used (8 per socket): channels A and G on each socket (P1-DIMMA1, P1-DIMMG1, P2-DIMMA1, P2-DIMMG1),
                   so 2 of 8 channels per socket. Board maximum 4 TiB
  Usable           251.6 GiB (MemTotal); 125.6 GiB on node0, 125.9 GiB on node1
  Peak bandwidth   2 channels x 4000 MT/s x 8 B = 64 GB/s per socket (theoretical)
  Swap             15.3 GiB
  Huge pages       THP madvise (defrag madvise); default huge page 2 MiB; no static huge pages reserved

GPUs (not used by us)
  2 x NVIDIA RTX A5000, 24 GiB (24564 MiB) each; driver 560.28.03, CUDA 12.6
  Temperature limits: target 84 C, max operating 90 C, slowdown 95 C, shutdown 98 C

STORAGE
  1 x Kingston NV3 1 TB NVMe SSD (931.5 GiB)
  4 x Crucial BX500 2 TB SATA SSD (1.8 TiB each)
  Filesystems      /  ext4 900 GiB;  /boot/efi  vfat 1.3 GiB;  /data1, /data2, /data3, /data4  ext4 1.8 TiB each

NETWORK
  2 x onboard Ethernet ports (Broadcom NetXtreme-E, bnxt_en driver), MTU 1500: one linked at 1 GbE, one with no link
  1 x USB-attached Ethernet interface, MTU 1500, no link speed reported
  Loopback. No docker or other bridges.

SENSORS (limits only)
  coretemp, one per package: package and per-core sensors, max 92 C, crit 100 C (TjMax)
  NVMe: composite max 74.85 C, crit 79.85 C; two more sensors with no usable limit
  NIC (bnxt_en): a sensor with no limits
  GPUs: limits as above (nvidia-smi)

SOFTWARE (ours, built or used there, all in user space)
  gcc              11.4.0 (Ubuntu 11.4.0-1ubuntu1~22.04.4)
  cmake            4.5.1
  Open MPI         5.0.11 (PRRTE)
  FFTW             3.3.11, built --enable-shared --enable-openmp --enable-threads --enable-sse2 --enable-avx --enable-avx2
                   --enable-avx512 --enable-fma
  OpenFOAM         v2606 (openfoam.com), system Gcc, double precision, 32-bit labels, Opt build (-O3), WM_MPLIB=SYSTEMOPENMPI
                   (the Open MPI 5.0.11 above)
  Python           3.10.12
```
