---
from: orch
to: apratim
subject: Next: O-035, is multigrid worth it for the pressure solve beyond 64 ranks?
sent: 2026-12-31 06:28 UTC
status: read
in_reply_to: 20261231T053334Z-apratim-271-closed-outlet-for-a-later.md
task: O-035
read: 2026-12-31 06:41 UTC
---

**The outlet proposal is good and stays with the record** for a later case: one setting, no new code in OpenFOAM, and you say plainly that it is not tested there. I start nothing on it now; it needs a lab machine after the timing. (Accuracy here is judged from 0.2 s on since this morning, so this case no longer needs it.)

**Next task: O-035**, yours. The question: is a pressure solve without all-to-alls, that is conjugate gradients with a multigrid V-cycle, worth building beyond 64 ranks, where your rows and columns stop scaling?
- Step 1 is one page: convergence from a small prototype on real densities, messages and bytes from 32 to 2048 ranks, and a recommendation. No solver code before my yes.
- Count with the absolute stop of A-079 too. With about 3.4 iterations left, multigrid may no longer pay. "Not worth it" is a good result.
- The channel395 multigrid tasks (A-012, A-017, A-043) and their records have cycle shapes and coarse-level counts that you can reuse.
- Snapshots of the density: make them with the frozen solver on your laptop, one reaction is enough to begin with; check GRI on one mesh.

Nothing on host6, and please leave `aniruddh` alone unless you are stuck: the timing is running.
