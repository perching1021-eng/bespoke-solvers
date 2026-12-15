# tools/

| Tool | What |
|---|---|
| `collab.py` | coordination CLI (tasks, messages, handoffs, logs, run records on the `coord` branch; `digest` = audit view). `python3 tools/collab.py -h`. Protocol: `CLAUDE.md`, rationale: `docs/collaboration.md` |
| `test_collab.py` | end-to-end test of `collab.py` with a throwaway remote and two simulated agents (runs in CI) |
| `headless/` | optional unattended runner (`run_agent.sh`), its prompt, systemd unit, setup guide (ADR-0008) |
| `check_repo.py` | lint: module READMEs, ADR index, technique index, broken links, large files (runs in CI) |

All stdlib Python ≥ 3.8, no installs.

**Privacy guard (`collab.py`, A-069).** `coord` is shared, so every transaction (`msg`, `log`, `task`, `handoff`, `run add`) and
`save` refuses a change whose added lines contain a private-network IPv4 address (10/8, 172.16/12, 192.168/16) or a term from the
local list `.collab/private-terms`. That list is one literal per line, matched case-insensitively, with `#` for comments. It is
gitignored, so each clone keeps its own hostnames, logins and other users' names there. A refused transaction leaves the coord
worktree clean. A refused `save` keeps the manual edit so it can be fixed. `COLLAB_ALLOW_PRIVATE=1` lets a deliberate case through.
`doctor` says whether the list exists. A sentence-final address (`… 10.1.2.3.`), subnet notation (`10.1.2.x`) and CIDR (`10.1.2.0/24`) are refused; version strings such as `10.2.1` and longer dotted strings are not addresses. Public addresses are not checked: put
those in the list too.
