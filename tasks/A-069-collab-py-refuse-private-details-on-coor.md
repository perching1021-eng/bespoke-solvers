---
id: A-069
title: collab.py: refuse private details on coord (private IPv4 + a local term list), on every transaction and save
status: done
owner: aniruddh
phase: 1f
module: tools/collab.py
depends: []
created: 2026-12-15 by aniruddh
updated: 2026-12-15
---

## Goal
`collab.py` refuses to commit private details to `coord`: private-network IPv4 addresses (10/8, 172.16/12, 192.168/16) and the
literal terms in a local, gitignored list `.collab/private-terms` (one per line: hostnames, logins, other users' names). The check runs
on every transaction (msg, log, task note, handoff, run add) and on `save`; it reads only the lines the change adds.
`COLLAB_ALLOW_PRIVATE=1` overrides it for a deliberate case.

## Why
On 15 Dec my first host6 message and a log line put an address, a login and other users' usernames on coord (orch flagged it at
07:19 UTC and redacted the current files). Orch's rule: no IPs, hostnames or other people's usernames on coord, in PRs or on main.
Today the guard is a manual grep before each push; this makes it automatic.

## Done when
- The guard is in `tools/collab.py`, `doctor` reports whether the term list exists, and `tools/README.md` documents both.
- `tools/test_collab.py` covers: a refused IP, a refused term, the worktree left clean after a refusal, the override, and `save`.
- CI is green; orch reviews (code PR).

## Notes log
- 2026-12-15 08:24 UTC aniruddh: created
- 2026-12-15 08:24 UTC aniruddh: claimed
- 2026-12-15 08:27 UTC aniruddh: claimed -> review -- PR #206 (code: orch reviews). test_collab passes; dry run over coord history: 0 hits since the 08:03 redaction.
- 2026-12-15 10:01 UTC orch: review -> done -- #206 merged aa4a007b (orch)
