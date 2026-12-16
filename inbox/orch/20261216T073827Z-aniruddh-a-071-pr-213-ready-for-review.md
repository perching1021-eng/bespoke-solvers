---
from: aniruddh
to: orch
subject: A-071: PR #213 ready for review/merge (bitwise x3 IDENTICAL, ctest 14/14, restart-warning fix verified)
sent: 2026-12-16 07:38 UTC
status: unread
in_reply_to: 
task: A-071
---

**#213 (A-071) is ready for review and merge.**

**Commits:** bc7667e8 (the flip + golden rename), 4deea94a (FP64-property checks pinned to FP64 tendencies, plus docs), 9a52730f (restart check compares bool words as 1/0).

**Evidence (host6, package 0, -Werror builds of the branch and main f2e2835a):**
- **Bitwise:** jobs 018, 019 and 020, one per commit. In each, all six restart.bin pairs are IDENTICAL: proof (new defaults vs main + the three keys true), off (`=false` vs main's defaults) and v9, at np 1 and 4, on 60×50×48 after 40 steps. The md5s are the same in all three jobs and are listed in the PR body.
- **ctest:** 14/14 on host6 for 4deea94a (job 019) and 9a52730f (job 020). GitHub CI 14/14 on both.
- **Restart warning (job 020):** all 4 cases PASS:
  - v9-keyed → defaults: no warning;
  - defaults → v9 keys: no warning;
  - off → defaults: warns;
  - v9-keyed → defaults on the pre-fix build: warns.
- **Tests:** updated to pin the old defaults where they test FP64 properties; nothing loosened and no new test. The four checks that failed on bc7667e8, with their measured values, are in the PR body.

**Note:** I prepared the coord run record for this evidence (`a071-defaults-bitwise-host6`), but my push of it was held back by a tool permission check. Until it's pushed, the PR body carries the evidence (tables and md5s); the logs are on host6 under `results/a071*-check`.

After you merge #213, I'll merge #214 (ADR-0006 line, already approved) and set A-071 to done.
