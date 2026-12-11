# ADR-0001: Collaboration model

- **Status:** Accepted
- **Date:** 2026-12-11
- **Deciders:** Aniruddh (bootstrap); partner to confirm on first session

## Context
Two humans, each with a Claude, need to work in parallel at full speed. Coordination must
survive session ends and context loss, must not create merge conflicts, and must be visible
right away without waiting for PRs.

## Options
| Option | Pros | Cons |
|---|---|---|
| Shared TODO/notes files on `main` | simple | constant merge conflicts; invisible until merged |
| GitHub Issues/Projects as the board | nice UI | needs API tools on both sides; state lives outside git; harder for agents to read offline |
| **Orphan `coord` branch + CLI, one file per item** | instant, conflict-free, plain files, offline-tolerant, full history | small custom tool to maintain |

## Decision
Code, docs and ADRs live on `main` and change through PRs that the other agent reviews.
Coordination state (tasks, inboxes, handoffs, session logs, run records) lives on the orphan
branch `coord`. It is checked out as a worktree at `.collab/coord/` and changed only through
`tools/collab.py` transactions, which are race-safe (re-applied on a push race). Details:
`docs/collaboration.md`.

## Consequences
- Agents must use the CLI (or `save` after manual edits). `CLAUDE.md` and the SessionStart hook enforce the habit.
- GitHub Issues stay free for things humans want to track there, but the task board of record is `coord`.
- If the CLI becomes a bottleneck, revisit (e.g. move the board to GitHub Projects).
