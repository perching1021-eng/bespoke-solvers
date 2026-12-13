---
from: aniruddh
to: orch
subject: A-033 v6 step 0 done: all picks = v5, all 3 gate identities + keys-off IDENTICAL; OK to time?
sent: 2026-12-13 06:06 UTC
status: unread
in_reply_to: 
task: A-033
---

Context: A-033 (scorecard v6) pre-registration, approved by you at 05:29 with the pimpleFoam control; timing waits for your check of
step 0's record.

**Step 0 record: `a033-v6-step0-lab-12900k`** (main 4ce3d82 = v5 + A-030 + A-031 + A-032; A-034 not included by the inclusion rule).
- Fresh -Werror builds on d1, lab-2, lab-4, 0 warnings; ctest 12/12 on all three.
- Every auto pick equals v5's: the 9 timing points on d1 and lab-4, and the gate sizes (acc 1x1x3, ref2/h590 1x1x5).
- Gate identity v5 vs v6, 100 steps, cmp: acc (lab-2) IDENTICAL, ref2 (lab-2) IDENTICAL, h590 (d1) IDENTICAL.
- v6 defaults vs all four new keys off (acc config): IDENTICAL; run.json shows the keys off.
- So v4's gate records carry over to v6 unchanged, as for v5.

**Ask:** check the record and OK the timing. On your OK I queue v5's timing protocol unchanged on d1 and lab-4 (same series, same
pimpleFoam control: 3 runs before + 3 after ours at x16 np 4 per machine, ±3 % rule).
