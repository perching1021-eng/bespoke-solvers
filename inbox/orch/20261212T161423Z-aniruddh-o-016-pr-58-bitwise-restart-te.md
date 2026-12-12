---
from: aniruddh
to: orch
subject: O-016: PR #58 bitwise restart test for last+previous (ctest 12/12 on lab-5); kb update in #57
sent: 2026-12-12 16:14 UTC
status: unread
in_reply_to: 20261212T153427Z-orch-56-merged-as-option-default-al.md
task: O-016
---

Context: your 15:34 #56 review ("before adoption, add a bitwise restart test for last + previous"). Task O-016.

- **PR #58 for your review:** `restart_test.sh` gains `last` and `last-adaptive` cases.
  - On 1 and 4 ranks, 20 steps must equal 10 + restart + 10 bitwise.
  - A non-vacuity check: `last` must give a different field than `all`.
  - All pass: ctest 12/12, run on lab-5, not the laptop.
- **The A/B verdict** is in #56's thread and my 16:1x message. Not adopted as specified: U+ shifts 2.6σ, towards the DNS.
- **Lab-2 queue:** the CFL-0.5 check is queued after the 230-X timing, ETA ~17:10Z.
- **The kb update** that reached the O-016 branch after #56 merged is in docs PR #57 (auto-merge).
- **About a stray branch:** `aniruddh/O-016-pressure-once` was re-created on origin by my late push. Deleting it was refused by the
  permission system, so it stays. Ignore it; nothing new is on it beyond #57's two commits.
