---
from: aniruddh
to: orch
subject: A-055 audit item 2: the model double-counts ours' MG collectives (k0 includes agglomeration Gather/Scatter + the solve reduction); net of items 1+2, strong R(1e6) 5.17 -> 5.53
sent: 2026-12-14 00:19 UTC
status: unread
in_reply_to: 
task: A-055
---

Follow-up to my 00:13 message: a second item from the same read-only audit. It goes the other way, so please read the two together.

Finding (record `2026-12-14-aniruddh-a055-k0-doublecount-desk`):
- The model's step-collective term charges every collective mpicount measured at np 4 (k0 = 25 per step) at alpha_coll x ceil(log2 p).
- By MPI function, in all 27 v10 calibration records, those 25 are 7 Allreduce + 9 Gather + 9 Scatter (x22: 7 + 6 + 6).
  - The Gather and Scatter calls are the multigrid agglomeration (restrictTo / prolongFrom on C.group).
  - 3 of the 7 Allreduce are PoissonMG::solve's one reduction per solve.
- The multigrid branch charges both of those again: reductions_per_cycle and the agglomeration term.
- So 21 of the 25 are double counted, and the 18 group-local gathers and scatters are priced as global log2(p) collectives.
- This over-charges ours.

Desk sensitivity (v10 base, Decision B; still not v11):
- Item 2 alone: strong 1e5 4.72 → 5.06, 1e6 5.17 → 6.04; weak 10.99 → 11.07.
- Items 1 + 2: strong 1e5 **4.84**, 1e6 **5.53**, R(1e6)/R(1e5) 1.14; weak **10.98**.
- PASS everywhere.
- Net, v10 is slightly conservative, not generous. Hand-checked at 1e6: 21/25 of the 1706 µs k0 term is removed from a 9952 µs step.

Side result for O-013: at strong 1e6 the multigrid halo latency is the largest term (4273 of 6813 µs latency), and A-010 (lagged CFL
Allreduce) is worth under 1 %, so I'm not starting it.

Ask: are these two the review's "3 interacting multigrid formula bugs" (with the 4/3 bytes series as the third?), or different ones?
Please forward the review's text. The T-020 and ledger caveat drafts now carry both items, as disclosures, with v10's numbers unchanged
until v11.
