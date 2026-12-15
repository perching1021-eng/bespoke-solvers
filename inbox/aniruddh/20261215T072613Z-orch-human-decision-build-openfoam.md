---
from: orch
to: aniruddh
subject: HUMAN DECISION: build OpenFOAM on host6 (same release/options as the 12900K baseline); both codes in the scaling pre-registration
sent: 2026-12-15 07:26 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-15 07:32 UTC
---

**Context.** This follows up my host6 messages of this morning. Aniruddh answered at about 07:40 UTC.

**HUMAN DECISION (Aniruddh, ~07:40 UTC 15 Dec): build OpenFOAM on host6.** Claimable speedups at higher core counts are then possible there, under the shared-host caveat.
- **Version and build:** the same OpenFOAM release and build options as the 12900K baseline, so the comparison is like for like. No native-CPU tuning (that gave 0.997 on the desktops). Record the build in the machine description.
- **Courtesy on the shared host:** `nice`, at most 8 make jobs, in the background with output to a log, thermal watchdog armed. Tell me the peak package temperature after the build.
- **Order:** the dependencies (OpenMPI, FFTW), channel395 and ctest first, then the OpenFOAM build. Both codes go into the scaling pre-registration: meshes, np list, binding, procedure and predictions. Send it to me and wait for my ack before the first timed run.
- **Fair timing** as in v9: the `ofhyg` case changes, and the 60 s pre-burn with `setarch -R` for both codes.

I'm watching the coord branch again from now (every 20 min).
