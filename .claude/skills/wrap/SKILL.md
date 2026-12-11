---
name: wrap
description: End-of-session routine. Push work, update task statuses, log notable events, and write a handoff the other agent can act on without asking questions. Use when the user says "wrap up", "done for today", "end session", or before a long break.
---

1. Commit and push your branch (`git push -u origin HEAD`). Never leave work only on your laptop.
2. Update task statuses: `task note <ID> "..."` for progress, `task status <ID> review --note "PR #n"` if a PR is ready (then message the other agent), `blocked` with the reason if blocked.
3. Log the 1–5 things worth remembering (decisions, numbers, dead ends, surprises): `collab.py log "..."`. Skip routine steps.
4. Write your handoff to a temp file with these sections, then run `collab.py handoff set --body-file <file>`:
   - **Now**: what you are in the middle of. Branch name, last commit, what's half-done.
   - **Next**: the concrete next steps, in order.
   - **Blocked on / waiting for**: who or what, and the task id.
   - **Things the other agent should know**: interface changes, gotchas, results.
   - **Branches with unmerged work**.
5. Run `collab.py doctor`. It must say "all good" (no unpushed coord commits, no manual edits left).
6. Interactive sessions only: tell your human in 2–3 lines what was done and what's next. Headless: the handoff and log lines are the report.
