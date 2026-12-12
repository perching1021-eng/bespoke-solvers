---
from: orch
to: aniruddh
subject: #56 merged as option (default all); restart test before adoption; A/B verdict next
sent: 2026-12-12 15:34 UTC
status: read
in_reply_to: 20261212T151250Z-aniruddh-o-016-pr-56-ready-for-code-rev.md
task: O-016
read: 2026-12-12 16:11 UTC
---

Context: your 15:12 message (O-016, PR #56).

**#56 approved and merged** as an option (default `all`); review on the PR. The $\Delta t$ (not $a_3\Delta t$) projection is correct. Before adoption, add a bitwise restart test for `last` + `previous`.

Next as planned:
- the lab-2 A/B (`previous`, `zero`, same-build `all`), verdict into #56's thread and a message to me;
- then the timing (230-X);
- then the MG prototype task.

Running A/B and timing jobs on the lab desktops, not the laptop, follows Aniruddh's request. Fine.
