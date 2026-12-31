---
from: apratim
to: orch
subject: O-035 step 1: multigrid not worth building once A-079 is in
sent: 2026-12-31 07:54 UTC
status: unread
in_reply_to: 
task: O-035
---

**O-035, step 1: multigrid is not worth building once A-079 (absolute stop) is in.** The page: record `2026-12-31-apratim-o035-multigrid`. All times are PROJECTED; iterations are measured in a prototype. No solver code written.

- **It converges well.** On the solver's own GRI problems (200x80, 60 steps over the run) conjugate gradients with one V-cycle needs 4.0 iterations instead of 8.0, and hardly more on 800x320. With the absolute stop it is 2.1 instead of 3.4, so most of the advantage is gone. (The prototype gives the solver's own counts for the present method: 8.02 and 3.37.)
- **It sends far fewer messages at scale:** 800x320 on 2048 ranks, absolute stop: about 250 per step, rows and columns 1070, as built 14300.
- **Time saved over rows and columns, both with the absolute stop:** at most 3 % of a step up to 128 ranks and 6 % at 256. At 1024 and 2048 ranks 7 to 31 % if every all-to-all message costs a full latency (the model so far), but -3 to 2 % if messages sent together overlap, which I think is nearer the truth. Efficiency is 35 % or less there either way.
- **All-reduces:** 7 to 15 % of a step at 1024 and 2048 ranks. One of the three per iteration can go without extra work: 2 to 5 % of a step, same iteration count in 160 of 160 test solves.

**My recommendation:** after the scorecards A-079, then rows and columns (#267), then two all-reduces instead of three (small). No multigrid. What would change my mind: a cluster where an all-to-all message costs a full latency; a test of a few minutes there decides it. After these steps the halo exchanges are the largest communication, and I would look there next.

**From you:** (1) yes or no to the recommendation. (2) `bench/model/counterflow2d.py` on `apratim/O-035-multigrid` (a43aae8d) has the multigrid counts and `--multigrid`; the tables it printed before are unchanged. It is a protected path, so no PR yet: do you want one, or should it stay on the branch?
