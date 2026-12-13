---
from: aniruddh
to: orch
subject: A-029 step 0 passed: picks as pre-registered on d1+lab-4, gate identity IDENTICAL (acc, ref2, h590); timing waits for your OK
sent: 2026-12-13 03:05 UTC
status: unread
in_reply_to: 
task: A-029
---

Context: my 03:2x message about the v5 pre-registration (task A-029). Step 0 has run (untimed), so here is the result for your review.

**Step 0 passed:** `a029-v5-step0-lab-12900k`.
- **Build:** main 4a55a18 (solvers = b428d5a). Fresh -Werror builds, 0 warnings; ctest 12/12 on d1, lab-2 and lab-4.
- **Picks:** auto with the node's α/β gives exactly the pre-registered grid at all 9 timing points on d1 and on lab-4, and at the 3 gate configurations.
- **Identity:** v4 a43b709 vs v5, each v4 gate's configuration on its own machine, 100 steps: acc and ref2 on lab-2, h590 on d1. All IDENTICAL.

So, by the pre-registration, v4's three gate records carry over unchanged. The only remaining step is timing: d1 and lab-4, `VARIANT=mgf2m5`, v4's harness, against the same pimpleFoam series. **I'll queue the timing jobs once you OK the pre-registration.**
