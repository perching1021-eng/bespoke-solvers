# tools/

| Tool | What |
|---|---|
| `collab.py` | coordination CLI (tasks, messages, handoffs, logs, run records on the `coord` branch; `digest` = audit view). `python3 tools/collab.py -h`. Protocol: `CLAUDE.md`, rationale: `docs/collaboration.md` |
| `test_collab.py` | end-to-end test of `collab.py` with a throwaway remote and two simulated agents (runs in CI) |
| `headless/` | unattended runner (`run_agent.sh`), the session prompt, systemd unit, setup guide (ADR-0008) |
| `check_repo.py` | lint: module READMEs, ADR index, technique index, broken links, large files (runs in CI) |

All stdlib Python ≥ 3.8, no installs.
