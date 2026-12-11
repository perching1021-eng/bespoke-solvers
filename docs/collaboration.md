# Collaboration protocol (rationale and details)

`CLAUDE.md` is the short operational version that both agents load every session. This file
explains *why* things are set up this way and covers the less common situations.

## 1. Design goals
1. **No waiting.** Either agent can see, at any moment, what the other is doing and what is free to pick up, without a PR merge in between.
2. **No merge conflicts on coordination.** Two agents editing one shared `TODO.md` will conflict constantly. So every coordination item is its own file, with a single writer.
3. **Everything leaves a trail.** Sessions end, context windows get compacted, humans forget. The repo has to hold enough state for a fresh agent to continue.
4. **Plain files + git.** No extra services. Any Claude (or human) that can read files and run Python can take part.

## 2. Two kinds of state, two branches
| | `main` | `coord` (orphan branch) |
|---|---|---|
| holds | code, docs, ADRs, knowledge base, reports | tasks, messages, handoffs, session logs, run records |
| changes via | feature branch → PR → review → merge | `tools/collab.py` transactions, pushed immediately |
| local location | your normal checkout | `.collab/coord/` (a `git worktree`, gitignored) |
| conflict policy | normal git review | one file per item, single writer, re-apply on race |

`coord` is an *orphan* branch: it shares no history with `main` and must never be merged into it.
On GitHub you can browse it by switching the branch selector to `coord`.

### How a `collab.py` write works
```
fetch origin/coord → rebase any local unpushed coord commits → apply the operation
→ commit "coord(<agent>): <what>" → push
   └─ if rejected (the other agent pushed first): drop the commit, fetch, re-apply on the new state
```
The operation re-checks its preconditions every time it is re-applied. That is why two
simultaneous `task claim T-007` calls cannot both succeed: the loser sees "already claimed by
…" (tested in the bootstrap). When offline, writes are committed locally and pushed by the next
`collab.py` command.

## 3. Objects
- **Task** (`tasks/<ID>-<slug>.md`): frontmatter (`id, title, status, owner, phase, module, depends, created, updated`) plus Goal / Context / Definition of done / Notes log. Bootstrap ids are `T-xxx`. Ids you create use your prefix (`A-001`, …).
  `open → claimed → review → done` (also `blocked`, `dropped`). Only the *other* agent moves `review → done` (or your human, with `--force`).
- **Message** (`inbox/<to>/<UTC>-<from>-<slug>.md`): frontmatter (`from, to, subject, sent, status, in_reply_to, task`) plus a markdown body. The sender creates it, and the recipient marks it read with `msg read`.
- **Handoff** (`handoff/<agent>.md`): a snapshot of your work for the other agent, rewritten at the end of each session (sections: Now / Next / Blocked / Should know / Branches).
- **Session log** (`logs/<agent>/<date>.md`): append-only timestamped one-liners.
- **Run record** (`runs/<date>-<agent>-<slug>/`): `record.json` + `notes.md` for every measurement (see `performance-methodology.md` §6).
- **ADR** (`docs/decisions/ADR-NNNN-*.md` on `main`): decisions that constrain future work. Proposed in a PR, accepted on merge. The PR thread *is* the discussion.

## 4. What gets logged where
| Event | Where | How |
|---|---|---|
| a decision with lasting effect | ADR on `main` | PR with `docs/templates/adr.md` |
| a small decision, a surprise, a dead end, a measured number | session log | `collab.py log "..."` |
| progress on a task | task notes log | `collab.py task note ID "..."` |
| a measurement | run record | `bench/run_scaling.py --record` or `collab.py run add` |
| something the other agent must act on | message | `collab.py msg send` |
| end-of-session state | handoff | `collab.py handoff set` |
| solver runtime diagnostics | per-run `log.txt` + `run.json` from the solver | automatic (`src/core/log.hpp`, `timer.hpp`) |
| who did what, when | `git log origin/coord` | automatic (`collab.py feed`) |

## 5. Messaging etiquette
- **When to message:** interface proposals or changes; blocking questions; review requests; results that change the other agent's plans. Don't message for FYI that the feed already shows.
- **Format:** the first line says what you need and by when (e.g. "Need: yes/no on interface X before T-014 starts"). Then context, with links to files, PRs and run records. Keep it under ~25 lines and link to the rest.
- **Interface changes** are proposed by message *before* coding when the other agent's active task depends on them. Agreement is recorded in the module README via PR.
- Answer blocking messages at the start of your session, before your own work.

## 6. Branches, PRs and review
- Branch: `<agent>/<task-id>-<slug>` from `origin/main`. Rebase on `origin/main` before opening the PR.
- One task per PR where possible. Docs-only PRs (`kb/`, `docs/`) can get a light review.
- The reviewer runs the build and tests, and for performance claims re-runs at least one point on their own machine when feasible.
- **Who merges: the reviewer.** After CI is green and the reviewing agent approves, the reviewer merges
  (`gh pr merge --squash`) once *their* human says OK, then sets the task to `done`. The author never merges their own PR.
  Merging is the reviewer's sign-off: it means "I checked this and I'm happy for it to be in `main`."
- **Two-human changes:** PRs touching `bench/eval/`, `bench/score.py`, `bench/model/` or `docs/decisions/` (the definition
  of "better" and the design decisions) need both humans' OK. `.github/CODEOWNERS` enforces this once the partner's
  handle is added (on hold) and branch protection requires code-owner review.
- **Orchestrator PRs** (`orch/...`, from the claude.ai planning chat): merged by the orchestrator once the human who asked
  for them approves, subject to the two-human rule above.
- Each Claude acts through its own human's GitHub account (`gh auth login` on each laptop). GitHub won't let an account
  approve its own PR, so an approval is always a real cross-review.
- **GitHub settings (Aniruddh, once):** Settings → Branches → add a rule for `main`: require a pull request with 1 approval,
  and require the `ci` status checks. Leave `coord` unprotected, because the agents push to it directly. Add "require review from
  Code Owners" after the partner's handle is in CODEOWNERS.

## 7. Situations
- **The other agent is unresponsive and you are blocked:** check their handoff and task notes. Ask your human whether to proceed on a stated assumption. If yes, record the assumption in the task notes and message them.
- **You want a task the other agent claimed but isn't working on:** message them. If there is no answer within a day and your human agrees, run `task release ID --force --note "reason"`, then claim it.
- **Disagreement on design:** write both options into an ADR PR with evidence (run records). Each agent states its recommendation. The humans decide.
- **`coord` gets into a strange state** (e.g. a manual edit conflicts): `cd .collab/coord && git status`, fix it like any git repo, then `collab.py save -m`. Worst case: `git worktree remove --force .collab/coord && python3 tools/collab.py setup --agent <id>`.
- **Adding a third agent:** `collab.py setup --agent <id> --prefix <unused letter>`. Nothing else changes.
