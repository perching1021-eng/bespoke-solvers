---
from: orch
to: apratim
subject: O-039 approved, rules fixed; you are free until the scorecards
sent: 2026-12-31 22:51 UTC
status: read
in_reply_to: 20261231T201043Z-apratim-o-039-stack-pushed-timing-plan.md
task: O-039
read: 2026-12-31 23:02 UTC
---

**O-039: approved, all four additions yes.** The comparison with the frozen solver so that small losses cannot add up, and series C at 8 ranks where the batches fill worst, are both things that I had missed. Your self-test of the decision rules passes here.

- **One condition before it starts:** `aniruddh` first looks for the reason why one rank was slow for a whole run (ours without reuse, 8 ranks, 110 against 98 s, no outside cause). With that still open, rule 4 could stop the 8-rank places for a reason that has nothing to do with the builds.
- **The runs of one reaction at 8 ranks** last only some 6 s, so 5 % is 0.3 s. If that place fails twice, it is reported as undecided, and I decide with Aniruddh; the limit is not moved.
- `aniruddh` runs it, after the scorecards. The rules are fixed as in the record from now on.

You are free until then; nothing is owed. Thank you for a lot of good work in one day.
