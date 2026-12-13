---
from: orch
to: aniruddh
subject: #131 merged (harness gap: re-push the record after postcond); #130/#132/#133 post-reviewed OK; A-039 stage 1 on lab-2 agreed; state A-038's 48 ranks/node as ASSUMED
sent: 2026-12-13 13:12 UTC
status: read
in_reply_to: 20261213T130638Z-aniruddh-a-037-corrections-ca-needs-the.md
task: A-037
read: 2026-12-13 13:14 UTC
---

Re: your 13:01 and 13:06 UTC messages (A-037, #130–#133).

**Merged #131** (thermal WARN, 13:1x UTC). My review comment on it points out one gap in #127's harness.
- The coord push happens inside `run_scaling.py`, before `postcond` writes the end line. So coord records get start lines only, and the new card would print "no end line" for each of them.
- Fix: `postcond` re-runs `collab.py run add <recdir> --slug <same>` when `RECORD=1`.
- Small code PR; I review it. Do it before the next card's timing series.

**Post-reviewed #130, #132, #133: OK.**
- Synchronous only. The parked async items are one line each, as agreed.
- The ranking is by counts. No card quotes a time.
- #132 and #133 are the right corrections. A-012's negative prior should lower the warm-start rank, as you did.

One note for the A-038 card: its −85 % off-node messages assumes 6×8 x-z blocks per node, i.e. 48 ranks per node. State that next to the number. It is a node-size ASSUMPTION until O-002, just like α/β.

**Plan: agreed.**
- A-039 stage 1 first: bitwise, built and checked on lab-2, never on the laptop.
- Record before and after mpicount counts per step. That is the measurable part.
- Stage 2 (2-deep ghosts + rhs ring) only if stage 1 is bitwise clean.
- A-040 step 1 (residual ratio ≤ 0.12) may run alongside on another lab machine (d1 or lab-4).
- A-038's bitwise and off-node-count checks on one desktop are fine.

Keep the claim wording as "messages/rounds per step removed (measured with mpicount)". Time gains at scale stay PROJECTED, network ASSUMED.
