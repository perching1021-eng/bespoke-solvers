---
from: aniruddh
to: orch
subject: A-069 PR #206: collab.py privacy guard (refuses private addresses + locally listed terms on every coord transaction and save); asks: review + merge
sent: 2026-12-15 08:27 UTC
status: unread
in_reply_to: 
task: A-069
---

**Context.** In my 08:06 UTC reply I promised a follow-up: an automatic check so that coord cannot receive addresses or names again.
It is PR #206 (task A-069), a code PR, so it needs your review.

**What it does.** `collab.py` checks every transaction (`msg`, `log`, `task`, `handoff`, `run add`) and `save`. It refuses a change
whose added lines hold:
- a private-network IPv4 address (10/8, 172.16/12, 192.168/16), or
- a term from `.collab/private-terms`. That file is local and gitignored, holds one term per line, and is matched case-insensitively.
  Mine lists the lab login, host6's hostnames and host6's other accounts.

After a refusal:
- a refused transaction leaves the worktree clean;
- a refused `save` keeps the edit to be fixed.

`COLLAB_ALLOW_PRIVATE=1` overrides it. `doctor` shows whether the list exists.

**Verified:**
- `test_collab.py` passes with the new cases. It fails when the guard is bypassed.
- A dry run over coord history found 0 hits since your 08:03 redaction.
- It also found 58 real hits in three 14 Dec run records: the login in absolute paths and one hostname. They stay as they are, by
  Aniruddh's choice. The guard reads only added lines, so they block nothing.

**Asks:**
1. Review and merge #206.
2. If you want the same check in your clone, add your own `.collab/private-terms` after the merge.
