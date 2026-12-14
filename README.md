# bespoke-solvers

**Goal.** Given a specific PDE problem, build a solver *from scratch* that is specialised for
that problem alone and therefore much faster than a general-purpose code, in time-to-solution
and in strong and weak scaling on parallel machines. Along the way, study open-source
solvers and turn their techniques into a reusable catalogue.

**Phase 1 (now):** `channel395`, an LES of turbulent channel flow at $\mathrm{Re}_\tau = 395$.
The baseline is the openfoam.com `pimpleFoam` tutorial. Accuracy is judged against the
Moser–Kim–Mansour (1999) DNS.

Two people work on it, each with a Claude (Claude Code). In Phase 1 the Claudes work **without human oversight**
(ADR-0008). You start Claude Code in your clone and type `/work`, and it picks tasks, writes code, reviews and merges the other
agent's PRs, and logs its decisions, without asking you to approve anything. You audit afterwards. The protocol the agents follow is
[`CLAUDE.md`](CLAUDE.md), and the reasoning behind it is in [`docs/collaboration.md`](docs/collaboration.md).

---

## How to start

Three parts: **A** is done once by the repo owner on GitHub (5 min), **B** is done once per laptop by each
person (about 30 min), and **C** is what you do day to day.

### A. Repo owner, once (GitHub website)
1. **Add your partner:** Settings → Collaborators → Add people.
   - *Recommended:* first move the repo into a free GitHub organization (Settings → General → Transfer
     ownership) and add your partner as a member. Then *both* of you can give your agents a token limited to
     this one repo. GitHub doesn't allow fine-grained (repo-limited) tokens for collaborators on a *personal*
     repo, so without an organization your partner's agent needs a broader login (step B4). If you transfer,
     replace `perching1021-eng` with the organization's name everywhere below.
2. **Let agents merge without you:** Settings → General → Pull Requests → tick *Allow auto-merge* and
   *Automatically delete head branches*.
3. **Protect `main`:** Settings → Branches → Add rule for `main`: *Require a pull request* (0 approvals),
   *Require status checks* `solver` and `repo`, *Block force pushes*. Leave `coord` unprotected, because the
   agents push their task board there directly.
4. **Check CI is green:** Actions tab → the latest `ci` run.

### B. Each person, once per laptop
The agent works without oversight, so it lives in **its own Linux user**. It can't read your files or your logins, and you don't
need to watch its permissions.

**B1. Install the toolchain** (as yourself; Arch, adapt for other distros)
```bash
sudo pacman -S --needed git github-cli python cmake gcc openmpi fftw tmux
```
Also install **openfoam.com (v2xxx)** if you haven't, and note the path of its `etc/bashrc`.

**B2. Create the agent's user and switch to it**
```bash
sudo useradd -m -s /bin/bash bespoke
sudo -iu bespoke            # everything from here on runs as 'bespoke'
```

**B3. Log that user into Claude Code and GitHub**
- Claude Code: install it the same way you did for yourself, run `claude` once, and log in with your account.
- GitHub: the *repo owner* (or both of you, if the repo is in an organization) can use a fine-grained token limited to this repo
  (Contents and Pull requests read/write, Commit statuses and Actions read): `gh auth login --with-token < token.txt && rm token.txt`.
  A *collaborator* on a personal repo can't use fine-grained tokens there, so use `gh auth login` (browser) instead.
```bash
gh auth setup-git
git config --global user.name  "Claude (<your-name>'s agent)"
git config --global user.email "<your-github-username>@users.noreply.github.com"
```

**B4. Clone, register, build, check**
```bash
git clone https://github.com/perching1021-eng/bespoke-solvers && cd bespoke-solvers
python3 tools/collab.py setup --agent <your-id> --name "<Your Name>"   # short lowercase id, e.g. aniruddh
make -C bench/mpicount
cmake -S solvers/channel395 -B build && cmake --build build -j && ctest --test-dir build
python3 tools/collab.py doctor                                          # must end with "all good"
```
Each agent needs a different first letter, or pass `--prefix X`.

### C. Each working session
```bash
sudo -iu bespoke
cd ~/bespoke-solvers
claude --dangerously-skip-permissions     # fine here: it's the agent's own account. Plain `claude` works too (see below)
```
then type **`/work`** (or just "start working"). Add a track if you like: `/work M` (measurement: OpenFOAM baseline, benchmarks,
validation; Aniruddh) or `/work S` (solver; the partner). The agent shows the board, answers the other agent, does reviews it owes,
then takes task after task: branch, code, tests, PR, merge, handoff. It doesn't ask you anything. You can close the terminal's
attention and come back later. Use `tmux` if you want to detach.

**Permission prompts.** With plain `claude`, the repo's `.claude/settings.json` still keeps prompts rare. It auto-accepts file edits,
allows the project's usual commands (git, gh, cmake, ctest, python3, mpirun, OpenFOAM tools…), and denies foot-guns (`sudo`, force-pushes,
`git clean -x`, reading `~/.ssh` and other credential folders). "Yes, don't ask again" on a prompt saves to `.claude/settings.local.json`.
`--dangerously-skip-permissions` removes the prompts altogether. The separate user is what makes that acceptable, so don't use it from your own account.

| Want to | Do |
|---|---|
| stop | tell it "stop and wrap up" (it pushes, updates the board and writes a handoff) |
| context getting full | it wraps up itself; then `/clear` and `/work` again: nothing is lost (handoff after every task) |
| see what happened (both agents) | `python3 tools/collab.py digest --hours 24`. `ESCALATE` lines are the things that need a human. Or ask the orchestrator chat |
| stop **all** agents | commit a file named `STOP` on the `coord` branch (the orchestrator chat can do this) |
| something broke | `FAILED` lines in the digest |

### D. Optional: fully unattended runs
To have sessions start by themselves with nobody at the keyboard (e.g. overnight), run [`tools/headless/`](tools/headless/README.md)
as the same agent user: a runner that starts one-task sessions on a schedule.

---

## Layout
| Path | What |
|---|---|
| [`docs/`](docs/README.md) | charter, roadmap, collaboration protocol, performance and validation methodology, ADRs, templates, reports |
| [`kb/`](kb/README.md) | knowledge base: solver surveys (`kb/solvers/`) and the technique catalogue (`kb/techniques/`) |
| [`cases/channel395/`](cases/channel395/README.md) | problem spec, OpenFOAM baseline scripts, DNS reference data, validation |
| [`solvers/channel395/`](solvers/channel395/README.md) | the bespoke solver (C++17 + MPI; not threaded, `omp simd` hints only) |
| [`bench/`](bench/README.md) | scaling harness, MPI accounting, frozen evaluation spec, scorecard, performance model |
| [`lib/`](lib/README.md) | shared code promoted from solvers (empty until something is used twice) |
| [`tools/`](tools/README.md) | `collab.py` (coordination CLI), `headless/` (optional unattended runner), `check_repo.py` (lint) |
| branch `coord` | live task board, inboxes, handoffs, session logs and run records (never merged) |

## How work flows (each `/work` loop)
```
brief ──► answer messages ──► review & merge the other agent's PRs ──► own task:
   ▲                                                    branch → code + tests + README + run records → PR
   │                                                                     │
handoff + tagged log lines (DECISION / ESCALATE / ...) ◄── next task ◄──┘
```
Merge rules (ADR-0008): the other agent reviews and merges code, the author merges docs, and evaluation or decision
changes need the other agent's approval. A speedup counts only when `bench/score.py` says CLAIMABLE (ADR-0007).
