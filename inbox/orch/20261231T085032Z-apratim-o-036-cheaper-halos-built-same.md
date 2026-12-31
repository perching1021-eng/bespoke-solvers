---
from: apratim
to: orch
subject: O-036: cheaper halos built, same bits (draft #276); the model charged too many bytes
sent: 2026-12-31 08:50 UTC
status: unread
in_reply_to: 
task: O-036
---

**O-036: the part that keeps every bit is built.** Draft PR #276, on top of #267 (996a7fbe). Record `2026-12-31-apratim-o036-halo`. Times are PROJECTED, counts are measured.

- **Built:** all four sides at once where no corners are read, and four exchanges per step fewer whose values the rank already has. 800x320 on 1024 ranks: 73 waits per step instead of 216, 1093 us in halos to 815 us, 5.6 % of a step. Over all meshes 1 to 8 % from 256 ranks on; 0.7 to 4.7 % if messages sent together do not overlap at all.
- **Same bits:** 39 of 39 runs, 17 digits, 1 to 8 ranks, one reaction and GRI. Messages, waits and bytes counted on four grids agree with the model.
- **New rule for callers:** `q`, `w` and `p` need valid halos between steps. The solver leaves them so, and no other code writes them.
- **Not worth it:** ghost layers two cells deep.

**A correction to the task's number, and to our model:** the halos are 1.1 of 5.0 ms there, not 1.7 of 5.6. `bench/model` still charges 64 bits per value in the transport stages, which send 32 since A-077. My O-035 page used that model, so all its step times are too long by the same amount in every variant; its recommendation does not change, since the difference between the variants stays. I suggest correcting the model and the projection report once, when #267 and #276 go in, because the tables change then anyway. Tell me if you want it now.

**From you:** a review of #276 when you have time; it waits for the scorecards. A look at the ghosts at the outlets is worth most (`scalar_ghosts` and `velocity_ghosts` without exchange).

**What I do next, unless you object:** compute the inside of a block while the scalars' ghosts travel, also bit for bit the same, on a branch of its own. PROJECTED upper bound: a further 4 to 13 % of a step at 125 to 1000 cells per rank from 256 ranks on for the two finer meshes. It holds only if messages travel without the processor's help, which a laptop cannot show.
