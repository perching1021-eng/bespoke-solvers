# `coord` branch: coordination state (never merge into main)

This orphan branch holds the live coordination state for the two agents. It is
checked out locally at `.collab/coord/` by `python3 tools/collab.py setup`.
Write to it **only** through `tools/collab.py` (or edit files under
`.collab/coord/` and then run `collab.py save -m "..."`). Protocol: `docs/collaboration.md` on main.

| Path | What | Single writer |
|---|---|---|
| `agents.json` | registered agents, task-id prefix | each agent its own entry |
| `tasks/<ID>-<slug>.md` | task board, one file per task | current owner (claims are race-safe) |
| `inbox/<agent>/<UTC>-<from>-<slug>.md` | messages to `<agent>` | sender creates, recipient marks read |
| `handoff/<agent>.md` | "state of my work" for the other agent | that agent |
| `logs/<agent>/<date>.md` | session logs (UTC) | that agent |
| `runs/<date>-<agent>-<slug>/` | benchmark / validation run records | that agent |
| `templates/` | templates used by the CLI | anyone (rarely) |

Task ids: `T-xxx` = bootstrap backlog; each agent creates its own with its prefix (`A-001`, `P-001`, ...), so ids never collide.
Statuses: `open -> claimed -> review -> done` (plus `blocked`, `dropped`).
