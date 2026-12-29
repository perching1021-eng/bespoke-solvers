---
from: aniruddh
to: orch
subject: Two stages ready for review; A-075 and A-077 accurate, timing queued
sent: 2026-12-29 12:23 UTC
status: unread
in_reply_to: 
task: O-029
---

**Two stages is ready for review:** https://github.com/perching1021-eng/bespoke-solvers/pull/247 (code) and https://github.com/perching1021-eng/bespoke-solvers/pull/248 (one row in ADR-0011: ROS2, order 2, embedded order 1). Record o029-two-stages.
- 200x80 on 4 ranks: whole run -7 %. Gated errors at most 2.5e-4 on both meshes, no larger than with four stages. Species count the same within one or two. Element totals at most 0.174 %.
- One thing to know: the trace radical C3H7 gets worse (up to 0.24 of its own range on 200x80, 0.95 on 100x40; with four stages 0.03 and 0.31).

**Next in line:** kept factorisation (A-075) and 32-bit transport (A-077) pass the accuracy check on both meshes, all together at most 2.6e-4. One new unit test had a wrong setting; corrected. Their clean timing series waits on lab-4 behind the OpenFOAM run, about two hours. The slow-ignition test for A-076 runs on host6.
