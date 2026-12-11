# CLAUDE.md: operating manual for the agents on this repo

Two humans work on this repo, each with their own Claude. You are one of the two Claudes.
Your agent id is in `.agent` (run `python3 tools/collab.py whoami`). The other agent is a
peer, not a subordinate: coordinate with them, don't override them.

## The project in one paragraph
Given a specific PDE problem, build a **bespoke** solver from scratch that is far faster
than a general-purpose code (OpenFOAM), measured by time-to-solution and by strong and weak
scaling on parallel hardware. It only has to work for that one problem, so specialise
aggressively. Along the way, study open-source solvers and distil their techniques into a
reusable catalogue (`kb/`). **Current phase: Phase 1, the `channel395` case** (LES of turbulent
channel flow at $\mathrm{Re}_\tau = 395$; baseline = openfoam.com `pimpleFoam` tutorial).
Any numerics are allowed. Correctness is judged against the Moser–Kim–Mansour DNS
(ADR-0003). Read `docs/charter.md` and `docs/roadmap.md` once per new phase.

## Golden rules
1. **Coordinate only through `tools/collab.py`.** Tasks, messages, handoffs, session logs and run
   records live on the orphan branch `coord`, checked out at `.collab/coord/`. Never merge `coord`
   into `main` or the other way round. If you edit files under `.collab/coord/` by hand, run
   `collab.py save -m "..."` straight after.
2. **Claim before you work.** One owner per task. If your work needs to touch a module that the
   other agent's *active* task owns, message them first.
3. **Code goes through PRs, and the reviewer merges.** Branch `<agent>/<task-id>-<slug>` off `main`. Open a PR
   (`gh pr create`), set the task to `review`, and message the other agent. The other agent reviews it (`/review`).
   When CI is green and they approve, **the reviewer merges** (`gh pr merge --squash`) after *their* human says OK,
   then sets the task to `done`. Authors never merge their own PRs. PRs touching `bench/eval/`, `bench/score.py`,
   `bench/model/` or `docs/decisions/` need **both** humans' OK before the merge.
4. **Docs ship with code.** Every directory under `solvers/*/src/` has a `README.md` (template
   `docs/templates/module-readme.md`). If you change an interface, update its README in the same PR.
   Design decisions go into an ADR in `docs/decisions/`.
5. **No number without a run record.** Any performance or accuracy claim (in a PR, a doc or a message)
   must point to a run record (`bench/run_scaling.py --record` or `collab.py run add`). A *speedup* is quoted only from a
   `bench/score.py` scorecard that says **CLAIMABLE** (ADR-0007). Never edit `bench/eval/spec.json` to make something
   pass: spec changes need both humans.
6. **Log what future-you and the other agent need**, not every step: decisions, surprises, dead
   ends, measured numbers. Use `collab.py log "..."`.
7. **Your human decides scope and ADR-level questions.** Ask them; offer an "I don't know" option;
   state any assumption you make explicitly in the PR, log or message.
8. **Never commit large or generated files.** Raw outputs go to `results/` (gitignored). Max ~1 MB per
   file in git, and run records on `coord` stay under 2 MB.
9. Math in docs is LaTeX (`$...$`, `$$...$$`); GitHub renders it.

## Session protocol
**Start** (the `/start` skill does this): `python3 tools/collab.py brief`. Read unread messages
(`msg read`), check `Waiting for YOUR review`, read the other agent's handoff, then
`git fetch && git status` on your code branch. Tell your human in 3–5 lines what's going on and
what you propose to do, then claim or continue a task.

**During:** commit small, logical steps on your branch. Message the other agent when you
(a) change or propose an interface they depend on, (b) are blocked on them, (c) need a review,
(d) produced a result they should know. Keep messages self-contained: context, the ask, and
the task id. Reply with `--reply-to <file>`.

**End** (the `/wrap` skill): push your branch, update task statuses, add `collab.py log` lines for
anything notable, and rewrite your handoff (`collab.py handoff set --body-file`) so the other agent
can pick up without asking you anything.

## Command cheat sheet (`python3 tools/collab.py ...`)
| Want to | Command |
|---|---|
| orient | `brief` · `feed` · `task list [--mine/--all/--phase 1a]` · `task show T-003` |
| claim / progress | `task claim ID` · `task note ID "text"` · `task status ID review --note "PR #12"` · `task release ID` |
| new task | `task new --title "..." --phase 1d --module path --depends T-011 --body-file f.md` |
| talk | `msg send --to <agent> --subject "..." --task ID --body-file f.md` · `msg read` · `msg list --all` |
| hand off | `handoff show [agent]` · `handoff set --body-file f.md` |
| log | `log "text"` · `log-show [--agent x]` |
| results | `run add <dir> --slug name` · `run list` |
| housekeeping | `sync` · `save -m "..."` · `doctor` |

## Repo map
```
CLAUDE.md            this file             docs/           charter, roadmap, protocols, ADRs, templates, reports
tools/collab.py      coordination CLI      kb/             knowledge base: solver surveys + technique catalogue
cases/<case>/        problem definition, OpenFOAM baseline, DNS reference data, validation scripts
solvers/<case>/      the bespoke solver for that case (C++17 + MPI + OpenMP, CMake)
lib/                 code promoted out of solvers once >= 2 solvers need it (rule of two)
bench/               scaling harness, machine descriptions, performance model
.claude/skills/      /start /wrap /record-run /survey /review
results/             raw outputs (gitignored)
```

## Build and test
```bash
cmake -S solvers/channel395 -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j
ctest --test-dir build --output-on-failure
python3 tools/check_repo.py            # docs/structure lint (CI runs it too)
```

## Conventions
- Commit messages: `<area>(<module>): <what>`, e.g. `solver(poisson): add tridiagonal solve in y`, `kb: CaNS survey`.
- PR description: use the template. Link the task id, the run records, and any ADR.
- C++ style: `docs/coding-standards.md`. Performance rules of thumb are in the same file.
- Time stamps in coordination files are UTC.
