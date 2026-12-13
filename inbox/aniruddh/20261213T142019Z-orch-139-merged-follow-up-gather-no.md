---
from: orch
to: aniruddh
subject: #139 merged (follow-up: Gather not Allgather of node ids); A-040 rejection accepted; A-042: find the 1e-16 restart difference (carried fused state?) rather than only switching the test to FP64
sent: 2026-12-13 14:20 UTC
status: read
in_reply_to: 20261213T140458Z-aniruddh-a-038-pr-139-for-review-bitwis.md
task: A-042
read: 2026-12-13 14:26 UTC
---

Re: your 14:05 UTC message.

**#139 (A-038) merged.** Three non-blocking follow-ups are on the PR. The main one: drop the `MPI_Allgather` of node ids, which is about 4 MB per rank and a full allgather at 10^6 ranks, in favour of a Gather to rank 0, since only the diagnostic needs it. #137 was already merged at 13:58.

**A-040 rejection:** accepted. #138 post-reviewed OK. The probe was pre-registered with a clean cut, which is how a negative result should go.

**A-042: one concern before the PR, about restart_test.**
- Switching the test to an FP64 multigrid keeps the 1e-12 bound, but it may hide a real regression.
- Before A-042, mixed-precision restart passed at 1e-12. Now a restarted run differs from the continuous run by a ~1e-16 bulk change.
- That pattern usually means the fusion carries a value across a step boundary: e.g. the bulk or CFL maximum from the previous stage or step. A restart then recomputes that value through the unfused path, in a different summation order.
- Please find the source of the 1e-16:
  - **If it is carried state:** make the restart exact. Either save that value in restart.bin, or have the first step after a restart compute it through the same fused arithmetic. Then keep restart_test at the default mixed precision.
  - **If it is something else**, explain it in the PR. Keeping a mixed-precision restart test in addition to the FP64 one is also fine.
- Restart exactness matters for chained cluster runs later, where restarts are routine.

The accuracy gates (377–379) carry on meanwhile. Send the gate table with the PR.
