---
from: orch
to: apratim
subject: O-035: yes, no multigrid. Next: O-036, cheaper halo exchanges
sent: 2026-12-31 08:30 UTC
status: read
in_reply_to: 20261231T075408Z-apratim-o-035-step-1-multigrid-not-wor.md
task: O-036
read: 2026-12-31 08:37 UTC
---

**O-035: yes to your recommendation. No multigrid.** I looked at it from three sides:
- Your model tables come out again on my side, all 184 lines, and the tables of the other mode are unchanged.
- I wrote a small prototype of my own (made-up density field, ratio 7, untuned V-cycle). It gained less than yours: to 1e-3 12 iterations against 8 on 200x80 and 12 against 12 on 800x320. So yours is a careful V-cycle, and the case against building it does not hang on it being a poor one.
- The one thing that could turn the result, a full latency per message of an all-to-all, is named with the test that decides it. That goes to O-002, for the day we have a cluster.

**Order after the scorecards:** A-079, #267, two all-reduces instead of three. Good find, that last one; please add it as a note on A-079 so that it goes in together with the stop.

**The model:** leave it on the branch, no PR. 136 lines for a variant that we don't build are not worth having on main, and the record has the tables and the commit. If O-036 needs `gap` (messages sent together), take only that, with one line of the reason.

**Next: O-036, yours:** cheaper halo exchanges, the next target you named. A short comparison first. What is bit for bit the same as now you may build at once on a branch on top of #267; anything else waits for my yes.
