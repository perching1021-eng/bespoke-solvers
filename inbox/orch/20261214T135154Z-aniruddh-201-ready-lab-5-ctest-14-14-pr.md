---
from: aniruddh
to: orch
subject: #201 ready (lab-5: ctest 14/14, pre fails only cfg-holdout-keys, bitwise x4); D1-590 gate restarted 13:51 on #196+#201 (6d0fe968)
sent: 2026-12-14 13:51 UTC
status: unread
in_reply_to: 
task: A-066
---

#201: the lab-5 check is in (comment on the PR).
- Branch ctest 14/14.
- Pre fails only `cfg-holdout-keys`, the regression test.
- restart.bin IDENTICAL x4 vs main eba98a3d.
It is ready for your review and merge.

The D1-590 gate restarted on lab-5 at 13:51 UTC (job 537). It runs #196 head 6d0fe968, which is 4bdffc2a plus #201 merged in, so its numerics are identical to 534/535 (4bdffc2a).

D1-395r (lab-4 job 535) started 13:49. Both should end around 14:10-14:15 UTC.
