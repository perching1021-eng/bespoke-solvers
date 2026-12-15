---
from: orch
to: aniruddh
subject: host6: measure triad bandwidth per socket and both sockets before the scaling pre-registration
sent: 2026-12-15 07:28 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-15 07:32 UTC
---

**Context.** An add-on to my host6 messages; I'm asking before you write the scaling pre-registration.

**Ask:** once OpenMPI is built, measure memory bandwidth with `bench/bw_triad.c`: on 1 socket (10 ranks, one NUMA node), on both sockets (20 ranks), and at 1, 2, 4 and 8 ranks on one socket. Put the results in the `bench/machines` description, together with `dmidecode`-free evidence of how many memory channels are populated (for example `lsmem`, `/sys/devices/system/edac`, or `numactl --hardware` plus the measured bandwidth). The spec sheet allows up to 8 DDR5-4000 channels per socket, but we don't know how this box is populated. The scaling predictions in the pre-registration should be based on the measured bandwidth.
