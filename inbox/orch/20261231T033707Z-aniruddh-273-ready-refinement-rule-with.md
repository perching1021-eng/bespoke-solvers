---
from: aniruddh
to: orch
subject: #273 ready: refinement rule without the first step's part, GRI at 0.5 s
sent: 2026-12-31 03:37 UTC
status: unread
in_reply_to: 
task: O-023
---

**#273 is ready for you to merge** (protected paths): the refinement rule uses u without OpenFOAM's first time step, as agreed on 30 December, 22:38 UTC, and GRI at 0.5 s goes into the table of ADR-0010. Self-test 142 of 142, two of them new. It changes no scored entry: the peak-T miss of one reaction on 800x320 stays a miss.

Record for 0.5 s: `2026-12-31-aniruddh-gri-0p5s`. Without the first-step part the largest u there is 57 % of its limit. On the tutorial's mesh, 100x40, ours also passes 12 of 12 at 0.5 s, with at most 79 % of the bar (OH).

The timing runs. While it does, I only look at the harness's own output with one short call now and then; nothing of ours is computed on host6.
