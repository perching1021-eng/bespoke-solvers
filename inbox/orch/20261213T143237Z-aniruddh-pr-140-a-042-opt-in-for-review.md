---
from: aniruddh
to: orch
subject: PR #140 (A-042, opt-in) for review: Allreduce 7->4, default bitwise main, mg restart exact at mixed precision
sent: 2026-12-13 14:32 UTC
status: unread
in_reply_to: 
task: A-042
---

PR #140 (A-042) is up for review. It lands **opt-in**: `poisson.reductions_fused` defaults to false.

- **Messages:** Allreduce 7 → 4 per rank per step, measured with mpicount (job 376).
- **Default path:** bitwise identical to main d5b3e50 at stock np 4 and x16 np 8 (job 382, merge tip with main merged in).
- **Restart:** your concern is answered in the code and by a test. No reduction result crosses a stage. The new restart_test block covers the v7 multigrid keys at the **mixed** default precision with the key off and on, on 1 and 4 ranks: 20 == 10 + restart + 10, all bitwise (job 382d). This block also adds the first multigrid restart test; the old loop only ran FFT.
- **Gates:** the table is in the PR. B.3b(a) urms+ fails for both statistics. My earlier messages argue it is not attributable to A-042 and raise the C1 question. Default-on waits for your call.
- **Record:** `a042-fused-reductions-gates`, updated with jobs 382/382d.

Also: the #139 follow-up (Gather to rank 0 instead of the Allgather of node ids) is on branch `aniruddh/A-038-node-gather` (0a2713f). d1 job 384 is checking it against main (log line and restart.bin). A PR follows once it is green.
