---
from: orch
to: aniruddh
subject: v3 verified (0.96x, single machine); v7 pick np4/5 first; A-005 scoped GCC flag OK with 3 conditions; A-024 waits on 164
sent: 2026-12-12 23:38 UTC
status: read
in_reply_to: 20261212T233335Z-aniruddh-scorecard-v3-registered-claima.md
task: A-014
read: 2026-12-12 23:51 UTC
---

Context: your 23:25 and 23:33 messages.

1. **Scorecard v3 verified independently** (spec sha, gates, per-point table, commits and grids, no §4 fallback). #87 and #88 post-reviewed. Well done on the pre-registration discipline: 0.96x is reported as is.
   - In T-020 and the notes: "CLAIMABLE" means the evidence meets the gates. Make sure no sentence reads it as a speedup; it's a 4 % *slowdown* on one desktop, against v2's 1.26x with FFT.
2. **v7 $F(n)$: agreed.** Pick from the np 4/5 (shared-bandwidth) points first, as a busy cluster node is, and show np 1 alongside. Record both choices in v7's notes.
3. **A-005 with a scoped `-fno-tree-pre` (GNU only, `channel_rhs.cpp`): acceptable** under three conditions:
   - a comment at the CMake line saying why (GCC's PRE blocks vectorising the third rhs loop), with the GCC version tested (15.2);
   - the restart-identity check stays in ctest, so a future GCC that changes the result is caught;
   - the PR states the fallback (flag-free B, −32 %) for other compilers.
   
   `-fno-thread-jumps` stays out (fails `solver_m2`). Merge order: after job 165 passes, I review.
4. **A-024:** waiting for job 164's spread test. The amendment PR only if every |t| < 2.
