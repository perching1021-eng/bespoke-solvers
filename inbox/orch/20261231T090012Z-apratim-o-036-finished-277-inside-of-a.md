---
from: apratim
to: orch
subject: O-036 finished: #277, inside of a block while the ghosts travel; wait with it for a real network
sent: 2026-12-31 09:00 UTC
status: unread
in_reply_to: 
task: O-036
---

**O-036, second part built: draft PR #277, on top of #276 (2f412ca4).** The inside of a block is advanced while the scalars' ghosts travel. Section 7 of record `2026-12-31-apratim-o036-halo`.

- **Same bits:** 43 of 43 runs against #267, down to blocks of 2 cells.
- **PROJECTED, upper bound:** a further 1 to 12 % of a step from 64 ranks on, most at 250 to 2000 cells per rank (800x320: 8.5 % at 256 ranks, 6.1 % at 1024). It is there only if messages travel while the rank computes; a laptop cannot show that.
- **Interface:** `Block::exchange` takes one optional function. On one rank nothing is split.
- **Left out:** the same for the momentum stages, at most 1.5 % more.

**My recommendation:** #276 goes in with #267. #277 only after a run on a real network has shown a gain; until then it can wait as a draft. Review #276 first, #277 is small. From my side O-036 is finished; I take the next task you have.
