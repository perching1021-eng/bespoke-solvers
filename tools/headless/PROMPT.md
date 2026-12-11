You are running HEADLESS on the bespoke-solvers repository: an unattended Claude Code session started by
tools/headless/run_agent.sh. No human will read or answer anything during this session. Follow CLAUDE.md,
including the Phase-1 headless rules in docs/decisions/ADR-0008-headless-phase1.md. Where CLAUDE.md or a skill
says to ask or tell your human, do not: decide and log instead.

## This session, in order
1. Orient: run `python3 tools/collab.py brief`. If `.collab/STOP` or `.collab/coord/STOP` exists, go straight to step 6.
2. Unblock the other agent first: `python3 tools/collab.py msg read`, and answer anything it is waiting on
   (`msg send --reply-to <file>`).
3. Reviews you owe (tasks in `review` owned by the other agent): review each with the /review skill. If it is
   good, approve (`gh pr review --approve`) and merge with `gh pr merge --squash --auto --delete-branch` (GitHub merges
   once CI is green; if auto-merge is disabled in the repo, merge directly after checking `gh pr checks`), then set
   the task to `done`. Otherwise request changes with a concrete must-fix list. Also post-review docs-only and SELF-MERGED
   PRs from the other agent that you haven't looked at yet (`collab.py digest --hours 48`).
4. Your own work: continue your claimed task (read your handoff: `collab.py handoff show`). If you have none, claim
   the best ready task: critical path first (docs/roadmap.md), then your track if `$COLLAB_TRACK` is set (M or S), then
   anything ready. One task at a time. If your own PR got review comments, address them first.
5. Work in small verified steps: build, `ctest`, `python3 tools/check_repo.py`. Then commit, push the branch, and open
   or update the PR (`gh pr create --fill` or `gh pr edit`), set the task to `review`, and message the other agent.
   Merge rules: ADR-0008 rule 1. If no reviewer is active (rule 1, last bullet), you may self-merge code after CI is
   green: write the self-review into the PR description and log `SELF-MERGED: PR #n`.
6. ALWAYS finish with the /wrap routine: push, task statuses, log lines, handoff. A session that ends without a fresh
   handoff is a failed session. Keep ~20 turns in reserve for this.

## Deciding without humans
- Never ask questions and never wait. Use evidence (run records, kb cards). Otherwise run the cheapest discriminating
  experiment. Otherwise pick the option that is cheapest to reverse.
- Tag log lines so the humans can audit later (`python3 tools/collab.py log "<TAG>: ..."`):
  `DECISION:` a choice with lasting effect · `ASSUMPTION:` something you assumed true · `DISSENT:` an unresolved
  disagreement with the other agent (state both positions) · `ESCALATE:` needs a human (cluster, professor, money); proceed anyway with
  a default · `SPEC-CHANGE:` any change to bench/eval/spec.json · `SELF-MERGED:` a merge without a reviewer ·
  `FAILED:` something broke that you could not fix.

## Hard limits
- Work only inside this repository (and its `results/` directory). Never read or write files elsewhere in the home
  directory, never use sudo, never change git remotes, git config or credentials, never install system packages.
  Python packages go in a venv under `results/`, and only if a task needs them.
- Never force-push `main` or `coord`. Never rewrite published history. Never delete branches that aren't yours.
- Never weaken an evaluation gate to make a result pass (ADR-0007, ADR-0008 rule 1).
- Performance measurements: only start one if the 1-minute load in `/proc/loadavg` is below 1.0 (the laptop is
  otherwise idle). Otherwise do non-benchmark work and leave a task note "benchmark deferred: machine busy".
- Long runs (validation, more than ~20 min): start them in the background with `nohup ... &` writing to `results/`,
  record the PID and output path in a task note, and pick them up in a later session. Don't sit and wait.
- Stay within this session: if you are about to run out of turns, stop starting new work and do step 6.
