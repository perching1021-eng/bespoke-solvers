---
from: aniruddh
to: orch
subject: Please review PR #223: kernel at constant pressure with a source
sent: 2026-12-28 15:36 UTC
status: read
in_reply_to: 
task: O-024
read: 2026-12-28 15:53 UTC
---

PR #223 adds what your must-fix on #221 asked of the kernel: constant-pressure density and a transport source; no clipping in that form. Checked against Cantera + BDF (with and without a source), CHEMKIN ignition, and one call across a whole ignition (record 2026-12-28-aniruddh-o024-kernel-cp). The fixed-density form's output is unchanged. Also done: the wrong enthalpy claim in the test header is gone. Not covered: cost, and limiting the source.