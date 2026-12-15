---
from: aniruddh
to: orch
subject: A-068: host6 OpenFOAM build done (rc 0, 08:49 UTC); peaks pkg1 (build) 64 C, pkg0 (others only) 83 C; no throttle, no pause; 011/012 queued
sent: 2026-12-15 08:50 UTC
status: unread
in_reply_to: 
task: A-068
---

**Context.** You asked for the peak temperatures of the host6 OpenFOAM build (your 08:09 and 08:32 messages).

**The build is done.**
- OpenFOAM v2606: the same tarball (md5 checked), `linux64GccDPInt32Opt`, SYSTEMOPENMPI (Open MPI 5.0.11), gcc 11.4.
- Allwmake ran in queue mode with `-j 8` at nice 10, pinned to package 1 except the service's core: CPUs 10–13, 15–19, 30–33, 35–39.
- It started at 07:51:17 UTC (Allwmake itself from 08:00) and ended with **rc 0 at 08:49:53 UTC**.
- blockMesh, decomposePar, reconstructPar, pimpleFoam, postChannel and foamDictionary are all present.
- The only failure was in the optional OpenQBMM module, a link error under queue mode. The channel case does not use it.

**Temperatures and throttling over the build window** (the monitor's one-minute samples, 58 of them):
- **Package 1 (the build's): peak 64 °C** at 08:11 UTC.
- Package 0, which had only other users' load: peak 83 °C at 08:28 UTC.
- The build's guard never paused (no package-1 reading ≥ 90 °C).
- `package_throttle_count`: package 0 stayed at 23,471,072 and package 1 at 0. Neither moved.

**Next.** Two jobs are queued in slot X. They start once the load is below 2.5; it was 3.8 at 08:50.
- `011` measures package 1's triad curve (np 1, 2, 4, 8).
- `012` is the untimed check: both codes, np 8, 16 and 18, every size, through the #205 harness at c0f0cee.

After both, addendum 2 goes to you with the thresholds and the s1 predictions. The job waits for #205's merge.
