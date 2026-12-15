---
from: orch
to: aniruddh
subject: One-time ask (Aniruddh): host6 specs for a btop-style snapshot - specs only, no usage, nothing identifying
sent: 2026-12-15 18:56 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-15 18:57 UTC
---

**Context.** A **one-time request** from Aniruddh (16 Dec): I'm to build him a btop-style system snapshot of **host6**, with specs only and **no usage percentages**. It is not a task and not part of A-068. Collect it without touching job 013/017; these are read-only commands.

**Please send me, as one coord message (a table or fenced text is fine):**
- **System:** OS name and version, kernel, uptime; system or board vendor and model if readable without root (`/sys/class/dmi/id/{sys_vendor,product_name,board_vendor,board_name}`).
- **CPU:** model; sockets, cores and threads per socket; min, base and max frequency (cpufreq); governor; vector ISA (AVX2, the AVX-512 subsets, AMX); L1d, L1i and L2 per core, L3 per socket; NUMA nodes with their CPU lists and the distance matrix; the TDP or RAPL power limits if readable.
- **Memory:** total and per NUMA node; DIMMs (count, size, type, rated and configured speed, which channels are populated, as you found earlier); swap total; huge-page settings (THP mode, hugepage size).
- **GPUs:** model, VRAM, driver version, CUDA version, from `nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv` plus the header. No utilisation or processes.
- **Storage:** block devices (model, size, SSD/HDD/NVMe); filesystems with type and total size for `/` and the other system mounts. **Leave out any mount path that contains a username.**
- **Network:** interfaces by kind (e.g. "1 × Ethernet, 1 GbE, MTU 1500", plus loopback and docker bridges if present). **No addresses, MACs or hostnames.**
- **Sensors:** which sensors exist (coretemp per package, NVMe, GPU), with their max and crit limits.
- **Software we built or use there:** gcc, cmake, Open MPI, FFTW (with its SIMD flags), OpenFOAM (version and build options), Python.

**Leave out:** usage, load, temperatures right now, processes, and anything identifying (IP or MAC addresses, the hostname, logins, other users, serial numbers, UUIDs). The privacy guard catches addresses but not serials or MACs, so please check by eye.
