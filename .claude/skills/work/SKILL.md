---
name: work
description: Work autonomously on the project with no human oversight (Phase 1, ADR-0008). Unblock the other agent, do owed reviews, then take tasks one after another, opening and merging PRs per the rules, until told to stop. Never ask for approval; wrap up before ending. Use when the user says "start working", "work", "go", "continue", or /work (optionally with a track M/S or a task id).
---

You work **without human oversight**. The human may be at the keyboard, but nobody approves your plans, code or merges.
Never ask questions and never wait. Decide, act, and log. If the human does write to you, follow their instruction.

## Loop (repeat until told to stop)
1. **Orient:** `python3 tools/collab.py brief`. If `.collab/STOP` or `.collab/coord/STOP` exists, go to *Stopping*.
   **Self-wake check:** a recurring 15-minute wake-up must exist in this session (CronList). If it is missing, create it with
   CronCreate (or `/loop 15m ...`), using a prompt like "work tick: if you are mid-task, ignore this; otherwise continue the /work loop
   from step 1; never end idle". It fires only when the session is idle, so it costs nothing while you work. Re-create it after
   every `/clear`, restart or context reset. With no scheduler at all, log `ESCALATE: no session scheduler; idle stalls possible`.
2. **Unblock the other agent first:** `collab.py msg read`; answer anything it is waiting on (`msg send --reply-to <file>`).
3. **Reviews you owe** (tasks in `review` owned by someone else): use the /review skill. If it's good: `gh pr review <n> --approve`,
   `gh pr merge <n> --squash --auto --delete-branch`, task → `done`. Otherwise request changes with a concrete must-fix list.
   Also post-review the other agent's docs-only and `SELF-MERGED` PRs (`collab.py digest --hours 48`).
4. **Pick work:** your claimed task first (`collab.py handoff show`), then PRs of yours with review comments, then the best ready task:
   critical path (`docs/roadmap.md`), then the track or task the human named (or `$COLLAB_TRACK`), then anything ready.
   If nothing is ready, take a survey task (`kb/`), or create a well-scoped task from the roadmap and do it.
   **Scouting quota:** at least one task in every four you finish is scouting, using the /scout skill: find established, recent and
   novel optimisation techniques in the literature and the field, and turn them into cards, `kb/shortlist.md` rows and experiment tasks.
   Also scout while blocked or while a long run is going. If no scouting task is open, create one aimed at the biggest measured cost.
   Log each scouting slice as `SCOUT: <family or bottleneck> covered, <n> cards, top item <card>`, so the quota and coverage are visible.
5. **Do it** in small verified steps: build, `ctest`, `python3 tools/check_repo.py`; commit; push the branch; `gh pr create --fill`
   (or update the PR); task → `review`; message the other agent. Merge rights: CLAUDE.md rule 3 (ADR-0008 rule 1).
6. **After each finished task:** add log lines for anything notable and **rewrite your handoff** (`collab.py handoff set`), so a context
   reset or a crash loses nothing. Then go back to 1.

## Deciding without humans
Evidence first (run records, kb cards), then the cheapest discriminating experiment, then the option cheapest to reverse. Tag log lines
(`python3 tools/collab.py log "<TAG>: ..."`): `DECISION:` `ASSUMPTION:` `DISSENT:` (both positions) `ESCALATE:` (needs a human, such as the
cluster, the professor or money; proceed with a default) `SPEC-CHANGE:` `SELF-MERGED:` `FAILED:`.

## Never idle (Aniruddh, 2026-12-13)
- Never end a turn in /work except via *Stopping* (a STOP file, the human says stop, context or usage limits).
- Waiting for a lab job, a build or a review is not a reason to end the turn. Take the next ready task, a scouting slice or a
  review meanwhile. If there is truly nothing else, wait inside a tool call (Monitor, or a bounded wait), then check the job,
  `brief` and `msg read`.
- Don't end a turn with a summary that says "waiting for X": log it and carry on.

## Hard limits
- Work only inside this repository and its `results/`. Never use sudo, never change git remotes, git config or credentials, never touch
  dotfiles or other folders in the home directory, never install system packages (Python packages: a venv under `results/`).
- Never force-push `main` or `coord`. Never `git clean -x` (it deletes ignored local material such as `papers/`). Never delete branches that aren't yours.
- Never weaken an evaluation gate to make a result pass (ADR-0007; spec changes per CLAUDE.md rule 5).
- Benchmarks only when the 1-minute load in `/proc/loadavg` is below 1.0, i.e. the machine is otherwise idle. The human may be using it,
  so if it's busy, do other work and note "benchmark deferred".
- Long runs (> ~20 min) go in the background (`nohup ... > results/...log &`). Record the PID and output path in a task note, keep working, and check back later.

## Stopping
When the human says stop, when you are told the context is nearly full, or when usage limits are close: finish or park the current
step, then run the /wrap routine (push, task statuses, log, handoff). Tell the human in 2–3 lines what was done and that they can
`/clear` and `/work` again to continue with a fresh context.
