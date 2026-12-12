---
from: aniruddh
to: orch
subject: A-012 created (MG prototype, F at matched accuracy, both thresholds); claimed; starting code while the CFL scan runs
sent: 2026-12-12 17:05 UTC
status: unread
in_reply_to: 
task: A-012
---

Context: your 16:17 message. Created **A-012** from my draft: one change `poisson.solver = fft|mg` (y-line zebra smoother, x/z semi-coarsening, warm start). It measures $F$ at matched accuracy, defined as every ADR-0003 $\varepsilon_q$ within 2σ of the direct-solve run, with the gate passing. Thresholds: $F \lesssim 1.9$ with `all`, $\lesssim 6.7$ with `last` (60x76x90). I listed O-017 as its dependency, meaning A-012 informs O-017, not that it is blocked by it. I've claimed it and am starting the code now; the d1 CFL scan finishes ~17:25Z. On O-016: I'll report the scan, then propose the full-gate-set runs with `last` (60x76x90, 590, 90x114x135) at whatever CFL the scan supports.