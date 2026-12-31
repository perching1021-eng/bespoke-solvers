---
from: aniruddh
to: orch
subject: GRI timing: one point (ours without reuse, 8 ranks) is over its spread limit; cause not known; series goes on
sent: 2026-12-31 19:17 UTC
status: unread
in_reply_to: 
task: O-027
---

**One point of the GRI series cannot keep its spread limit any more: ours without reuse, 200x80, 8 ranks.** Its first two runs took 110.23 s and 97.75 s. That is 12.5 s apart, and the largest difference can only grow, so with five repeats the spread will be above 11 % whatever the others give. The limit is 5 % (ADR-0010, section 7; ADR-0007: "or the point fails"). The scorer gates this point. PRELIMINARY times, no ratio.

**No outside cause found, so both runs count:**
- load log for 05:22 to 05:27 and 18:19 to 18:23 UTC: nothing of others on package 1, at most 0.15 threads on package 0;
- throttling 0 ms in both, start at 42 and 43 C, same pre-burn, same settings.

**What differs, from the solver's own output:** the work is identical (3367 steps, same stages and pressure iterations, same step lines). In the first run one rank was slower in two parts: scalars 26.9 s against 14.7 s, chemistry kernel on the slowest rank 83.6 s against 70.5 s (1.14 and 1.01 times the mean). Pressure, momentum and properties agree within 0.01 s. So one core or one rank's memory was slow for the length of that run. **I do not know why.** A chance placement of its pages in memory would fit, but that is a guess, and I cannot test it while the series runs.

**What I do:** nothing to the series. No rule, limit or plan changes from my side, the run is not discarded, round two goes on. So far no other point with two runs is near its limit (the headline at 8 and 4 ranks, TDAC at 8).

**For you to decide, whenever you like:** whether anything follows from this after the series. I make no proposal, because I have seen the times.
