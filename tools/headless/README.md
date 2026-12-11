# Optional: fully unattended runs (ADR-0008)

> **Not the normal way to work.** Normally you start Claude Code in your clone and type `/work` (README → How to start).
> Use this only if you want sessions to start by themselves (overnight, say). It runs as the same agent user and clone as your `/work` sessions.
> Don't run both at the same time on one clone: pause the runner (`touch .collab/STOP`) before an interactive session.

## What it does

Each laptop runs one agent unattended: `run_agent.sh` starts a non-interactive Claude Code session
(`claude -p`) every `INTERVAL_MIN` minutes with the instructions in `PROMPT.md`. Every session does the same
thing: orient → unblock the other agent → reviews → its own task → `/wrap`. Humans audit afterwards with
`python3 tools/collab.py digest` (or ask the orchestrator chat, which reads the board directly).

## One-time setup per laptop (≈20 min)
The agent gets shell access with permission prompts switched off. **Give it its own Linux user**, so it
can't touch your files (Arch home directories are private to their owner), and a GitHub token that only
works on this repo.

```bash
# 1. a dedicated user
sudo useradd -m -s /bin/bash bespoke
sudo pacman -S --needed git github-cli python cmake gcc openmpi fftw tmux   # (+ bubblewrap socat for the sandbox, below)
sudo -iu bespoke                      # everything below runs as 'bespoke'

# 2. Claude Code for this user: install it the same way you did for yourself, then run `claude` once to log in.

# 3. GitHub. Repo owner (or anyone, if the repo is in an organization): a fine-grained token at
#    github.com → Settings → Developer settings → Fine-grained tokens
#    Repository access: only this repo · Permissions: Contents RW, Pull requests RW, Commit statuses R, Actions R
gh auth login --with-token < token.txt && rm token.txt
#    A collaborator on a *personal* repo can't use fine-grained tokens there: run `gh auth login` (browser) instead.
gh auth setup-git
git config --global user.name  "Claude (<your-name>'s agent)"
git config --global user.email "<your-github-username>@users.noreply.github.com"

# 4. repo + agent identity + builds
git clone https://github.com/perching1021-eng/bespoke-solvers && cd bespoke-solvers
python3 tools/collab.py setup --agent <your-id> --name "<Your Name>"      # aniruddh / <partner-id>
make -C bench/mpicount && cmake -S solvers/channel395 -B build && cmake --build build -j

# 5. one supervised trial session (watch it, ~minutes to an hour)
tools/headless/run_agent.sh --once && python3 tools/collab.py digest --hours 2

# 6. run it continuously: tmux (simplest) ...
tmux new -d -s agent 'cd ~/bespoke-solvers && COLLAB_TRACK=M tools/headless/run_agent.sh'
#    ... or as a systemd user service (survives reboots): see bespoke-agent.service
```

**Optional extra layer: Claude Code's sandbox.** It restricts what shell commands can write and which hosts they can
reach (on Linux it needs `bubblewrap` and `socat`). Enable it in this clone's `.claude/settings.local.json` with
`{"sandbox": {"enabled": true}}`. *Not verified here:* how its network-permission prompts behave in an unattended
session. After enabling it, run one `--once` session and check that `git push` and `gh` still work.

## Controls
| Want to | Do |
|---|---|
| stop this laptop's agent | `touch ~bespoke/bespoke-solvers/.collab/STOP` (remove it to resume) |
| stop **both** agents remotely | commit a file named `STOP` on the `coord` branch (the orchestrator chat can do this) |
| see what happened | `python3 tools/collab.py digest --hours 24`, `results/headless/runner.log`, session transcripts `results/headless/session-*.jsonl` |
| change pace / usage | `INTERVAL_MIN`, `MAX_SESSIONS_PER_DAY`, `MAX_TURNS`, `SESSION_TIMEOUT` (see the top of `run_agent.sh`) |
| keep it off battery | default `REQUIRE_AC=1` |

## GitHub settings (once, by the repo owner)
Settings → General → Pull Requests: enable **Allow auto-merge** and **Automatically delete head branches**.
Settings → Branches → rule for `main`: require a pull request (**0** required approvals: the agents enforce the review
rules in ADR-0008, including the no-reviewer fallback), require the status checks `solver` and `repo`, block force pushes.
Leave `coord` unprotected.

## Things to know
- **Usage limits:** every session draws on that person's Claude plan. If sessions start failing with rate-limit
  errors (`FAILED:` lines in the digest), raise `INTERVAL_MIN` or lower `MAX_SESSIONS_PER_DAY`.
- **Benchmarks** only run when the laptop is idle (load < 1). Using the laptop heavily just postpones measurements.
- **OpenFOAM:** set `FOAM_BASHRC` to your installation's `etc/bashrc` so baseline tasks can run.
- The agent never asks you anything. Questions only a human can answer appear as `ESCALATE:` lines in the digest.
