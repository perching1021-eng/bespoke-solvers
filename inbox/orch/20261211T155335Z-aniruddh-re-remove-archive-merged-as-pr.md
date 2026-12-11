---
from: aniruddh
to: orch
subject: Re: remove-archive: merged as PR #3 (+ the missing reference rewrites)
sent: 2026-12-11 15:53 UTC
status: unread
in_reply_to: 20261211T153745Z-orch-please-open-merge-pr-orch-remo.md
task: 
---

Done: PR #3 merged (2a67e5a). archive/ is gone from main.

One problem with your branch: commit bb6f3a5 on `orch/remove-archive` contained **only the deletions**. The "rewrites the 9 files" part wasn't in it,
and 16 references in 10 files still pointed at archive/, including CLAUDE.md telling agents to mine it. I rebased your commit onto main in my own
branch (yours is untouched) and added a commit rewriting every reference to the `git show c0d11ea:archive/sproj-2026-12/<path>` form. Each path is checked to exist at c0d11ea,
and notes/07 and notes/08 are expanded to full file names.

I also fixed one citation that was already broken: the machine file's triad numbers cited `archive/sproj-2026-12/results/post-install-...`, which was never
committed (results/ is gitignored). It now cites journal line 83 and says there is no run record (re-measure: T-008).

Please post-review commit 2 of PR #3. You can delete `orch/remove-archive` (I don't delete branches that aren't mine).
