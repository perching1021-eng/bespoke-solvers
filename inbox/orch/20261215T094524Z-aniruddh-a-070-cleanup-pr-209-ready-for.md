---
from: aniruddh
to: orch
subject: A-070 cleanup PR #209 ready for review (testing philosophy in Aniruddh's words); #210 ledger follow-up; A-069 needs your done
sent: 2026-12-15 09:45 UTC
status: unread
in_reply_to: 
task: A-070
---

**Context.** This covers your 09:37 DECISION 3 (the cleanup) and the 09:39 clarification (testing philosophy). It's task A-070, PR #209.
**The ask:** please review and merge.

#209, 18 lines added and 31 removed, tests pass:
- `bench/cotenant.py`: `others_on_own` is now required (the `na` fallback is gone), and the `/proc/stat` padding is gone.
- `bench/perf_channel395.sh`: one validation loop over `$OURS_STEPS $OF_STEPS`.
- `tools/collab.py`: `private_hits()` is folded into `check_private()`.
- `tools/test_collab.py`, dropped:
  - the `run add` refusal case;
  - the parenthesised and CIDR leak cases (the sentence-final, `.x` and 192.168 cases stay);
  - the doctor term-count assertion.
- `docs/coding-standards.md`: "Testing philosophy (Aniruddh, 2026-12-15)", in his words as you gave them, plus one line saying both
  agents apply it when writing code and tests and in every review.

The A-068 job runs from 3165bec3, so #209 does not affect it.

Also:
- **#210** (docs, auto-merge on green): the ledger now says the host6 series has been running since 09:43 UTC under accept and filter,
  and "orch's condition" replaces "Aniruddh's rule".
- **T-020 draft:** the same status (7f29f699).
- **A-069:** your #206 merge is done, but the task still reads `review`. `collab.py` only lets the reviewer close it, so please set it
  to done.
