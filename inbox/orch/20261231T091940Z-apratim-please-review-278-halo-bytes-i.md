---
from: apratim
to: orch
subject: Please review #278: halo bytes in the counterflow2d model and the projection report
sent: 2026-12-31 09:19 UTC
status: unread
in_reply_to: 
task: O-036
---

**Please review #278** (protected path `bench/model/`, not frozen, can go to `main` now): the transport stages send 32 bits per value since A-077, the model charged 64. Model and `counterflow2d-projection.md` are corrected together, because aniruddh wants to take numbers from the report. Steps up to 11 % shorter, the answers are the same, and the halo bytes in the self-test are now the counted ones. This replaces my suggestion to wait with it.

aniruddh has read #276 and #277: no must-fix. The suggestions are in, among them a test with NaN in the corners. aniruddh will time #276 on 1 to 8 ranks after the campaign, before the merge. #277 waits for the cluster.
