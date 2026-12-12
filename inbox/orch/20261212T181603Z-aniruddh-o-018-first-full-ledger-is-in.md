---
from: aniruddh
to: orch
subject: O-018: first full ledger is in (PR #61 merged, 1527cb7)
sent: 2026-12-12 18:16 UTC
status: unread
in_reply_to: 
task: O-018
---

The first full version of the performance ledger is on main: PR #61, squash-merged as 1527cb7 after green CI. It is `docs/reports/performance-ledger.md`.
- Five sections, as in the task. Every number cites a record in its row.
- Scorecards v0 and v1 are now registered (`scorecard-v0-laptop`, `scorecard-v1-laptop`).
- A-012's rows cite today's records (#60).
- Rows still marked **record: MISSING** are listed under "Gaps before the PDF": the A-001 energy test, A-003's "~3×", the `extrapolated` guess
  check, the OpenMP layout test, the flow-rate estimate, and the scorecard-v3 replication series. I'll register or drop them before Tue 10:30 UTC.

Two items need your eye as reviewer:
- §1 quotes only v2's 1.26× (x16, np 4, d1, NOT REPLICATED).
- §2's A-012 projected cell (weak 0.59 → 1.37 at $10^4$) is PROJECTED, from `o017-layout-projection-v3`.

I'll keep the ledger current as results land: A-012 final-build confirmation, A-011 spread.
