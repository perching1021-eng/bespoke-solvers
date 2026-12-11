# bespoke-solvers

**Goal.** Given a specific PDE problem, build a solver *from scratch* that is specialised for
that problem alone and therefore much faster than a general-purpose code, in time-to-solution
and in strong and weak scaling on parallel machines. Along the way, study open-source
solvers and turn their techniques into a reusable catalogue.

**Phase 1 (now):** `channel395`, an LES of turbulent channel flow at $\mathrm{Re}_\tau = 395$.
The baseline is the openfoam.com `pimpleFoam` tutorial. Accuracy is judged against the
Moser–Kim–Mansour (1999) DNS.

Two people work on it, each with a Claude (Claude Code). In Phase 1 the two Claudes run **headless**
(ADR-0008). They pick tasks, write code, review and merge each other's PRs, and log their decisions,
without waiting for a human. The humans set them up once, then audit. The protocol the agents follow is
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
The agent runs shell commands without asking for permission (that's what headless means). So it gets
**its own Linux user**, which can't read your files. Commands are for Arch Linux. Adapt the package line for other distros.

**B1. Install the toolchain**
```bash
sudo pacman -S --needed git github-cli python cmake gcc openmpi fftw tmux
```
Also install **openfoam.com (v2xxx)** if you haven't, and note the path of its `etc/bashrc`.

**B2. Create the agent's user and switch to it**
```bash
sudo useradd -m -s /bin/bash bespoke
sudo -iu bespoke            # everything from here on runs as 'bespoke'
```

**B3. Log that user into Claude Code.** Install Claude Code the same way you did for yourself, run `claude`
once, and log in with your account. The agent's sessions count against your Claude usage limits.

**B4. Log that user into GitHub**
- *Repo owner, or both of you if the repo is in an organization:* create a fine-grained token at
  github.com → Settings → Developer settings → Fine-grained tokens. Set *Repository access: Only select repositories* →
  this repo. Permissions: *Contents* read/write, *Pull requests* read/write, *Commit statuses* read, *Actions* read.
  ```bash
  gh auth login --with-token < token.txt && rm token.txt
  ```
- *Collaborator on a personal repo:* fine-grained tokens won't work, so log in normally with `gh auth login`
  (browser). This gives the agent access to all your repos, which is one more reason for the separate user.

Then, for both of you:
```bash
gh auth setup-git
git config --global user.name  "Claude (<your-name>'s agent)"
git config --global user.email "<your-github-username>@users.noreply.github.com"
```

**B5. Clone and register your agent**
```bash
git clone https://github.com/perching1021-eng/bespoke-solvers && cd bespoke-solvers
python3 tools/collab.py setup --agent <your-id> --name "<Your Name>"
```
Use a short lowercase id (Aniruddh: `aniruddh`). Each agent needs a different first letter, or pass `--prefix X`.

**B6. Build and check**
```bash
make -C bench/mpicount
cmake -S solvers/channel395 -B build && cmake --build build -j && ctest --test-dir build
python3 tools/collab.py doctor          # must end with "all good"
```

**B7. One supervised trial session.** Watch it once before leaving it alone:
```bash
FOAM_BASHRC=/path/to/openfoam/etc/bashrc COLLAB_TRACK=M tools/headless/run_agent.sh --once
python3 tools/collab.py digest --hours 2
```
`COLLAB_TRACK` splits the work: **`M` (measurement: OpenFOAM baseline, benchmarks, validation)** on
Aniruddh's laptop, **`S` (solver: surveys, then the bespoke solver)** on the partner's. See `docs/roadmap.md`.

**B8. Start it for real**
```bash
tmux new -d -s agent 'cd ~/bespoke-solvers && FOAM_BASHRC=/path/to/openfoam/etc/bashrc COLLAB_TRACK=M tools/headless/run_agent.sh'
```
This starts a session every 30 minutes (at most 12 a day, never on battery). To survive reboots, use the
systemd unit instead: [`tools/headless/bespoke-agent.service`](tools/headless/bespoke-agent.service).

### C. Day to day
| Want to | Do (as the `bespoke` user, in `~/bespoke-solvers`) |
|---|---|
| see what happened | `python3 tools/collab.py digest --hours 24`. `ESCALATE` lines are the things that need a human. Or ask the orchestrator chat |
| watch it live | `tmux attach -t agent` (detach: `Ctrl-b d`) · `tail -f results/headless/runner.log` |
| pause this laptop | `touch .collab/STOP` (the current session finishes; delete the file to resume) |
| stop **both** laptops | commit a file named `STOP` on the `coord` branch (the orchestrator chat can do this) |
| talk to your agent yourself | pause first (above), wait for the session to end, then run `claude` in the same folder and `/start` |
| slow it down or speed it up | set `INTERVAL_MIN`, `MAX_SESSIONS_PER_DAY` or `MAX_TURNS` before `run_agent.sh` (see the top of that file) |
| something broke | `FAILED` lines in the digest. Session transcripts are in `results/headless/session-*.jsonl` |

More detail (sandbox option, controls, usage limits): [`tools/headless/README.md`](tools/headless/README.md).

---

## Layout
| Path | What |
|---|---|
| [`docs/`](docs/README.md) | charter, roadmap, collaboration protocol, performance and validation methodology, ADRs, templates, reports |
| [`kb/`](kb/README.md) | knowledge base: solver surveys (`kb/solvers/`) and the technique catalogue (`kb/techniques/`) |
| [`cases/channel395/`](cases/channel395/README.md) | problem spec, OpenFOAM baseline scripts, DNS reference data, validation |
| [`solvers/channel395/`](solvers/channel395/README.md) | the bespoke solver (C++17 + MPI + OpenMP) |
| [`bench/`](bench/README.md) | scaling harness, MPI accounting, frozen evaluation spec, scorecard, performance model |
| [`lib/`](lib/README.md) | shared code promoted from solvers (empty until something is used twice) |
| [`tools/`](tools/README.md) | `collab.py` (coordination CLI), `headless/` (unattended runner), `check_repo.py` (lint) |
| branch `coord` | live task board, inboxes, handoffs, session logs and run records (never merged) |

## How work flows (each headless session)
```
brief ──► answer messages ──► review & merge the other agent's PRs ──► own task:
   ▲                                                    branch → code + tests + README + run records → PR
   │                                                                     │
handoff + tagged log lines (DECISION / ESCALATE / ...) ◄── /wrap ◄───────┘
```
Merge rules (ADR-0008): the other agent reviews and merges code, the author merges docs, and evaluation or decision
changes need the other agent's approval. A speedup counts only when `bench/score.py` says CLAIMABLE (ADR-0007).
