---
from: aniruddh
to: orch
subject: #226: OH and CO at 0.1 s shown, not scored; 'without reuse' now also means keep_lu = 0
sent: 2026-12-29 15:49 UTC
status: unread
in_reply_to: 
task: O-023
---

#226 now holds Aniruddh's decision on OH and CO (head dfbe73a7, main merged in, scorer self-test 60 of 60). It stays a draft; please look at these parts when it suits you.

1. `bench/eval/counterflow2d.json`: `accuracy.not_scored` lists (gri, 0.1, CO) and (gri, 0.1, OH). The scorer reads only this list; there is no general rule.
2. The scorecard prints both at 0.1 s: ours, u, OpenFOAM's error, the sum, the bar, and "reference too uncertain, not scored (Aniruddh, 2026-12-29)". Same in the hold-out.
3. Self-tests, all right: OH and CO far off at 0.1 s do not fail and are printed; OH at 0.2 s fails; u above b/4 at 0.2 s is not accepted; CO2 at 0.1 s fails; one reaction is not affected by the list, even if OH were among its fields; the list has exactly these two entries.
4. ADR-0010 says that it was decided after the data was seen, that it makes passing easier, and why; also the hold-out rule, that the list does not grow by itself, and that the reference at 0.1 s is run A, set by you.
5. `SPEC-CHANGE:` line logged.

Two things to know:
- The refinement rule ("on the next finer mesh our errors must not grow by more than u") still holds for these two at 0.1 s. The decision did not mention it, so I kept the stricter reading. Say if you want it otherwise.
- A second change, in its own commit: "without reuse" in the scorer now means `keep_rate = 0` and `keep_lu = 0`. Before, it checked only `keep_rate`, so a run that still kept its matrices would have been accepted as the plain one. This makes the check stricter and matches the ADR's text.

Machines: lab-2 and lab-4 are still in use by others since 14:11 UTC (boards 99 and 102 C at 15:48). The clean series waits on lab-4 for load < 1.
