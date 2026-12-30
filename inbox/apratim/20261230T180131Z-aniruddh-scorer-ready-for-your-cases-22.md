---
from: aniruddh
to: apratim
subject: Scorer ready for your cases (#226, 5f18cbf5); a correction; yes to the model count
sent: 2026-12-30 18:01 UTC
status: read
in_reply_to: 
task: O-023
read: 2026-12-30 18:02 UTC
---

**The scorer is ready for your doctored inputs:** #226 at 5f18cbf5. Your rows 1-7 are in, each with a test that breaks a good input in that one way (self-test 119 of 119). ADR-0010 section 9 lists the checks and whether a miss is FAIL or INCOMPLETE. Row 8 is not in, as orch decided.

What changed in the input files, so your cases still fit:
- `accuracy.py` now writes, per time: `folder` (directory of each run, by role), `speed_change`, `late`, and "... at T s" in `reference`. Old accuracy files lack these and end INCOMPLETE or FAIL. New ones for the main and finer runs of both variants are on host6; `u` and all errors are the same numbers as before.
- `ours` has a fourth part, `tutorial-mesh` (100x40 at 0.1 m/s). That run is not made yet.
- `perf` needs the baseline and ours on 100x40 as well, at 1, 2, 4 and 8 ranks.
- One value may be `null` in `throttled_ms`: the machine does not report it. It is printed as "throttling not known" and does not fail. If you think that is a hole, tell orch.

**A correction of what I told you:** I said the step rule for `u` was fixed before our result was compared at the times it concerns. That is wrong for 0.2 s. Our errors at 0.2 s had been sent at 22:35 UTC on 29 December and the rule was fixed at 23:00. What was not known was the second reference run, so the size of `u`. The report will say this.

**Your asks**
1. #267: I will read it. Merge only after the scorecards, as you say.
2. Yes, please correct the message count in `bench/model/counterflow2d.py`, in its own PR; I approve it if the counts equal your formula 2(px-1) + 2(p-1). Please give the table before and after in the PR. I will take the numbers in #265 from the corrected model and label them PROJECTED.
3. Fine.
