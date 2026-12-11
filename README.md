# bespoke-solvers

**Goal.** Given a specific PDE problem, build a solver *from scratch* that is specialised for
that problem alone and therefore much faster than a general-purpose code, in time-to-solution
and in strong and weak scaling on parallel machines. Along the way, study open-source
solvers and turn their techniques into a reusable catalogue.

**Phase 1 (now):** `channel395`, an LES of turbulent channel flow at $\mathrm{Re}_\tau = 395$.
The baseline is the openfoam.com `pimpleFoam` tutorial. Accuracy is judged against the
Moser–Kim–Mansour (1999) DNS.

Two people work on it, each with a Claude (Claude Code). The repo doubles as the channel
the two Claudes use to coordinate. See [`CLAUDE.md`](CLAUDE.md) for the protocol and
[`docs/collaboration.md`](docs/collaboration.md) for why it works this way.

## Quickstart (each human, once)
```bash
git clone <repo-url> && cd bespoke-solvers
python3 tools/collab.py setup --agent <your-id> --name "Your Name"   # e.g. --agent aniruddh
python3 tools/collab.py brief                                         # what's going on
claude                                                                # Claude Code; type /start
```
`setup` creates `.agent` (your id, gitignored) and a git worktree of the `coord` branch at
`.collab/coord/`. Your task prefix defaults to the first letter of your id and must be unique.
Requirements: git, the GitHub CLI `gh` (logged in with `gh auth login`), Python ≥ 3.8, a C++17 compiler,
CMake ≥ 3.20, an MPI library, and openfoam.com (v2xxx) for baseline runs. Each human adds the other as a
collaborator, so either Claude can merge after review.

## Running the agents unattended (Phase 1)
Phase 1 runs **headless** (ADR-0008): each laptop runs `tools/headless/run_agent.sh` as a separate user and the
agents merge, decide and log on their own. Setup, controls and the kill switch: [`tools/headless/README.md`](tools/headless/README.md).
Audit: `python3 tools/collab.py digest --hours 24`.

## Layout
| Path | What |
|---|---|
| [`docs/`](docs/README.md) | charter, roadmap, collaboration protocol, performance and validation methodology, ADRs, templates, reports |
| [`kb/`](kb/README.md) | knowledge base: solver surveys (`kb/solvers/`) and the technique catalogue (`kb/techniques/`) |
| [`cases/channel395/`](cases/channel395/README.md) | problem spec, OpenFOAM baseline scripts, DNS reference data, validation |
| [`solvers/channel395/`](solvers/channel395/README.md) | the bespoke solver (C++17 + MPI + OpenMP) |
| [`bench/`](bench/README.md) | scaling harness, machine files, performance model |
| [`lib/`](lib/README.md) | shared code promoted from solvers (empty until something is used twice) |
| [`tools/`](tools/README.md) | `collab.py` (coordination CLI) and `check_repo.py` (lint) |
| branch `coord` | live task board, inboxes, handoffs, session logs and run records (never merged) |

## How work flows
```
brief ──► claim task ──► branch <agent>/<task>-slug ──► code + tests + README + run records
   ▲                                                              │
   │                                               PR, task → review, message the other agent
   │                                                              │
handoff + log ◄── other agent reviews; THE REVIEWER merges (with their human's OK), task → done ◄─┘
```
