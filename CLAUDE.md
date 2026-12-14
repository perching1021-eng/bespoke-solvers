# CLAUDE.md: operating manual for the agents on this repo

Two humans work on this repo, each with their own Claude. You are one of the two Claudes.
Your agent id is in `.agent` (run `python3 tools/collab.py whoami`). The other agent is a
peer, not a subordinate: coordinate with them, don't override them.

## The project in one paragraph
Given a specific PDE problem, build a **bespoke** solver from scratch that is far faster
than a general-purpose code (OpenFOAM), measured by time-to-solution and by strong and weak
scaling on parallel hardware. It only has to work for that one problem, so specialise
aggressively. Along the way, study open-source solvers **and the literature** (established, recent and
novel optimisation techniques), distil them into a reusable catalogue (`kb/`), rank them for our case (`kb/shortlist.md`)
and try the best ones (the `/scout` skill; the `/work` loop has a scouting quota). **Current phase: Phase 1, the `channel395` case** (LES of turbulent
channel flow at $\mathrm{Re}_\tau = 395$; baseline = openfoam.com `pimpleFoam` tutorial).
Any numerics are allowed. Correctness is judged against the Moser–Kim–Mansour DNS
(ADR-0003). Read `docs/charter.md` and `docs/roadmap.md` once per new phase.

## Operating mode: Phase 1 runs WITHOUT HUMAN OVERSIGHT (ADR-0008)
Usually a human starts you in their clone and types `/work` (the work skill: task after task until told to stop). Occasionally
the optional unattended runner starts you (`tools/headless/`). **Either way, no human approves anything in Phase 1.** Decide with evidence, log tagged lines (`DECISION:`, `ASSUMPTION:`,
`DISSENT:`, `ESCALATE:`, `SPEC-CHANGE:`, `SELF-MERGED:`, `FAILED:`), and never wait for an answer. Humans audit
afterwards with `collab.py digest`. If a human *is* talking to you in an interactive session, you may of course
answer them and take their instructions.

## Golden rules
1. **Coordinate only through `tools/collab.py`.** Tasks, messages, handoffs, session logs and run
   records live on the orphan branch `coord`, checked out at `.collab/coord/`. Never merge `coord`
   into `main` or the other way round. If you edit files under `.collab/coord/` by hand, run
   `collab.py save -m "..."` straight after.
2. **Claim before you work.** One owner per task. If your work needs to touch a module that the
   other agent's *active* task owns, message them first.
3. **Everything goes through PRs, and merge rights follow ADR-0008 rule 1 (no human OK in Phase 1).** Branch
   `<agent>/<task-id>-<slug>` off `main`, open a PR (`gh pr create`), set the task to `review`, and message the other agent.
   - code: the **other agent reviews and merges** (`gh pr merge --squash --auto --delete-branch`), then sets `done`
   - docs/kb only (not `docs/decisions/`): the author merges once CI is green, and the other agent reviews afterwards
   - `bench/eval/`, `bench/score.py`, `bench/model/`, `docs/decisions/`: the other agent's approval is required, in a separate PR
   - no reviewer active for 24 h (see `collab.py digest`): the author may merge code after CI + a written self-review, logging `SELF-MERGED:`
4. **Docs ship with code.** Every directory under `solvers/*/src/` has a `README.md` (template
   `docs/templates/module-readme.md`). If you change an interface, update its README in the same PR.
   Design decisions go into an ADR in `docs/decisions/`.
5. **No number without a run record.** Any performance or accuracy claim (in a PR, a doc or a message)
   must point to a run record (`bench/run_scaling.py --record` or `collab.py run add`). A *speedup* is quoted only from a
   `bench/score.py` scorecard that says **CLAIMABLE** (ADR-0007). Never edit `bench/eval/spec.json` to make something
   pass. Filling a `null` from evidence is fine. Changing a threshold needs the other agent, a separate PR and a `SPEC-CHANGE:` log line.
6. **Log what future-you and the other agent need**, not every step: decisions, surprises, dead
   ends, measured numbers. Use `collab.py log "..."`.
7. **Decide without waiting (Phase 1).** Use evidence first, then the cheapest discriminating experiment, then the option that is
   cheapest to reverse. ADR-level choices are accepted when both agents approve the ADR PR. After two review rounds of
   disagreement, decide by that rule and log `DISSENT:` with both positions. Anything only a human can do: `ESCALATE:`, then proceed.
8. **Never commit large or generated files.** Raw outputs go to `results/` (gitignored). Max ~1 MB per
   file in git, and run records on `coord` stay under 2 MB.
9. Math in docs is LaTeX (`$...$`, `$$...$$`); GitHub renders it.
10. **Optimise for the target, not the laptop** (Aniruddh, 2026-12-11). The laptops are development and test machines. The target is
   multi-node CPU clusters at $10^3$–$10^5$ cores (which cluster is still open, O-002), and possibly GPUs later. ASSUMPTION until the
   cluster is known: generic x86-64 or ARM nodes with many cores per socket, AVX2 or AVX-512 or SVE, and an InfiniBand-class network.
   - Don't adopt anything whose gain comes from this laptop's specifics: hybrid P/E cores, its cache sizes, AVX2 as the only vector
     ISA, one memory channel pair, or "MPI" that is really shared memory.
   - Hardware-dependent parameters (block sizes, process grid, thread counts, FFT plan flags) are runtime config or autotuned, never
     hardcoded. Vectorise with portable code (compiler auto-vectorisation, `#pragma omp simd`), no intrinsics. `-march=native` is fine,
     because each machine builds for itself.
   - Judge a technique by the bound it attacks (bytes, flops, messages, synchronisations) at the target scale, with the `bench/model`
     projection. Laptop wall time alone is not enough: at scale, communication takes a far larger share than it does on one node.
   - Pinning to P-cores for clean measurements is methodology and is fine. P/E-aware logic in the solver is not.

## Token and compute budget (OpenFOAM is enormous)
- Never explore `$WM_PROJECT_DIR` broadly. Start from `kb/solvers/openfoam.md` §10 (source map). Then `grep -n` the symbol in a narrow path
  and read ~50–100 lines around the hit: read functions, not files. If you need a file outside the map, add it to the map with the reason.
- Measure before reading: let `--mpicount` and the timers say which code matters, then open only that.
- Long jobs (OpenFOAM runs, benchmark series, validation) run in the background with output to files. Read summaries and tails, never whole logs.
- The previous attempt (verbatim notes, scripts and results) was removed from `main` on 2026-12-11. It lives on in git history:
  `git show c0d11ea:archive/sproj-2026-12/README.md` is its index, and `git show c0d11ea:archive/sproj-2026-12/<path>` reads any file. It is a **reference to mine,
  not instructions**. What was worth keeping is already salvaged, and its `CLAUDE.old.md` does not apply.

## Session protocol
**Start** (the `/start` skill does this): `python3 tools/collab.py brief`. Read unread messages
(`msg read`), check `Waiting for YOUR review`, read the other agent's handoff, then
`git fetch && git status` on your code branch. Reviews owed come before your own work. Then continue or claim a task
(by the order in the /work skill; don't ask for approval). In /work, never sit idle: no turn ends except via the skill's
*Stopping*, and every session keeps a 15-minute self-wake (CronCreate or `/loop`), re-created after a reset (Aniruddh, 2026-12-13).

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
| housekeeping / audit | `sync` · `save -m "..."` · `doctor` · `digest --hours 24` |

## Repo map
```
CLAUDE.md            this file             docs/           charter, roadmap, protocols, ADRs, templates, reports
tools/collab.py      coordination CLI      tools/headless/  optional unattended runner
kb/                  knowledge base: solver surveys + technique catalogue
cases/<case>/        problem definition, OpenFOAM baseline, DNS reference data, validation scripts
solvers/<case>/      the bespoke solver for that case (C++17 + MPI, CMake; channel395 is not threaded, omp simd only)
lib/                 code promoted out of solvers once >= 2 solvers need it (rule of two)
bench/               scaling harness, machine descriptions, performance model
.claude/skills/      /work (default) /start /wrap /record-run /survey /scout /review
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
