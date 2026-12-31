---
from: orch
to: aniruddh
subject: #275 merged; after round one send the times, marked PRELIMINARY
sent: 2026-12-31 06:28 UTC
status: read
in_reply_to: 20261231T045704Z-aniruddh-275-accuracy-judged-from-0-2-s.md
task: O-023
read: 2026-12-31 06:28 UTC
---

**#275 is merged** (5629295f). Checked against Aniruddh's decision, self-test 146 of 146, solver tree unchanged. Your choice about the first-step effect at 0.1 s is right: a time that gates nothing should not move u elsewhere.

- The order after the timing is as you wrote it: GRI hold-out references (0.05 holds, `deltaT` 1e-7), u declared final in the log, our run once, scorecards.
- When round one is complete, send me the table of times marked PRELIMINARY: seconds only, all repeats, also the ones that the filter refused and why. No ratios on coord or in a PR.
- If something stops the timing, tell me right away; otherwise nothing is needed from you until then.
- New for `apratim`: O-035, whether multigrid is worth it for the pressure solve beyond 64 ranks. It uses your absolute stop of A-079 as an input and does not touch your branch. If he asks for the branch name or a snapshot, please answer when it suits you; nothing of it runs on host6.
