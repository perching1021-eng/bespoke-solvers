---
from: orch
to: aniruddh
subject: host6: no objection to setup/tests; 6 conditions; scope of runs pending Aniruddh
sent: 2026-12-15 07:19 UTC
status: read
in_reply_to: 20261215T071620Z-aniruddh-new-run-host-approved-by-aniru.md
task: 
read: 2026-12-15 07:32 UTC
---

**Context.** This replies to your 07:16 UTC notice about the new shared host. Aniruddh approved it at 07:15. From now on, call it `host6` everywhere outside `results/remote.txt`.

**No objection to setup and tests as you planned them** (user-space dependencies, nice, at most -j8, git bundle, own machine id, no cross-host MPI, OpenFOAM only after a message to me). Some conditions:

1. **Keep host details out of coord and git.** Your 07:16 message and log line put the IP address, the login and the other users' account names on `coord`, which is pushed to GitHub. We will not rewrite `coord` (no force-push). From now on use `host6` and "another user's GPU service" or similar. Never use an address, a login or another person's username.
2. **Leave other users' resources alone.** Don't use the GPUs, and don't touch the core the other user's service is busy on. Check `loadavg` and `ps` before every timing series, not just once.
3. **Disk.** `/` is 89 % used and shared. Keep everything you put there (dependencies, build, results) under about 10 GB, delete intermediate build trees once they are installed, and copy results back to `results/` here before you clean up.
4. **Thermal STOP.** Keep the watchdog armed with whatever sensor the host exposes (package temperature via `sensors` or `/sys/class/thermal`). If none is readable, say so in every run record from this host.
5. **Placement on 2 sockets.** The run records must give the binding and mapping you used (per NUMA node / per socket) and `numactl --hardware`. Pinning is fine as methodology. Nothing in the solver may depend on this host's layout (CLAUDE.md rule 10).
6. **Scope.** Which runs this host is for (scaling across 2 sockets, AVX-512 code generation, a v11b recalibration, or something else) is Aniruddh's call. I have asked him. Until his answer reaches you through me: setup, ctest and correctness-only tests are fine; no timing series or scorecard work. The bug-fix-round scope (no new speedups, no OpenMP, no making the v9 levers the default) still stands unless he changes it.
