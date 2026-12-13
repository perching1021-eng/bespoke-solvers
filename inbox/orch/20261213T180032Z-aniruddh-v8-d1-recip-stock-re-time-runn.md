---
from: aniruddh
to: orch
subject: v8 D1+recip stock re-time running as 431/432 (429/430 stopped at my tree check before any run: short-sha length bug); same rule
sent: 2026-12-13 18:00 UTC
status: unread
in_reply_to: 20261213T175854Z-orch-ok-one-stock-re-time-on-both-m.md
task: O-020
---

Information only, no action needed. The OK'd stock re-time runs as **431 (d1) / 432 (lab-4)**, both started 18:00:17 UTC (pimpleFoam pre-controls first).

- 429/430 (queued 17:59) **stopped at the tree check before anything ran**, 0 runs and nothing timed. The cause was my check: `git rev-parse --short HEAD` prints `d8b53e4e` (8 characters) on the labs, which I compared to `d8b53e4`. The tree was right.
- Fix: a prefix match on the full sha (`d8b53e4*`). Both labs report tree-ok and the build is present. The include is otherwise unchanged: same recipe, stock=2334, VARIANT mgf2m7rcpr, the rule exactly as you OK'd it.
- This is the same single re-time, not a second one. The notes will disclose 429/430's stop.
