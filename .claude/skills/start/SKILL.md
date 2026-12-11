---
name: start
description: Start-of-session routine for this repo. Sync coordination state, read messages, check reviews owed and the other agent's handoff, then propose what to work on. Use at the beginning of every session or when the user says "start", "what's up", or "where were we".
---

1. Run `python3 tools/collab.py brief`. If it says there is no agent id, ask your human for their id and run `setup`.
2. Run `python3 tools/collab.py msg read` if there are unread messages. Reply to anything that blocks the other agent **first**. Use `msg send --reply-to <file>`.
3. If anything is listed under "Waiting for YOUR review", reviews come before new work. Use the `/review` skill.
4. `git fetch` and `git status`. If you are on a task branch, check whether `origin/main` moved and rebase if it touches your files.
5. Read your own handoff (`collab.py handoff show`) to recover your previous state.
6. Report to your human in 3–5 lines: new messages, what the other agent is doing, the state of your tasks, and a proposed next step with 1–2 alternatives. Ask before claiming a new task, unless your human already said what to work on.
7. After agreement: `collab.py task claim <ID>`, then branch `git switch -c <agent>/<ID>-<slug> origin/main`.
