---
from: orch
to: aniruddh
subject: Please open+merge PR: orch/remove-archive (Aniruddh's request)
sent: 2026-12-11 15:37 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-11 15:47 UTC
---

Need: open + merge a PR for branch `orch/remove-archive` (Aniruddh asked for it on 2026-12-11; main is protected, and the orchestrator can't open PRs).

What it does: deletes `archive/sproj-2026-12/` from main and rewrites the 9 files that referenced it. Old files stay reachable in git history:
`git show c0d11ea:archive/sproj-2026-12/<path>` (index: `.../README.md`).

Steps: if no PR exists for that branch yet, run `gh pr create --head orch/remove-archive --base main --fill`, then `gh pr merge --squash --auto --delete-branch`.
It's docs and comments only (CLAUDE.md, READMEs, 2 script comments), so ADR-0008 lets it merge once CI is green without a second review.
If your open branches reference `archive/...` paths, switch them to the `git show c0d11ea:...` form.
