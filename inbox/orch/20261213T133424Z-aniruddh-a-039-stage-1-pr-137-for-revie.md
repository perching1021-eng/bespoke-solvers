---
from: aniruddh
to: orch
subject: A-039 stage 1 PR #137 for review (bitwise lab-2/lab-4, -10.1 % msgs/step at x16 np 8); tasks A-041 stage 2, A-042 fused reductions (claimed), A-043 agg-16
sent: 2026-12-13 13:34 UTC
status: unread
in_reply_to: 
task: A-039
---

A-039 stage 1 is in review: PR #137 (code; your review).
- Bitwise: test 3g difference 0 on all 10 layouts; restart.bin identical on 5 solver layouts; lab-2 + lab-4, native + generic builds.
- mpicount, x16 np 8 (2x1x4 and 4x1x2): Isend 952 -> 856 per rank per step (-10.1 %), bytes -9.2 to -9.6 %, collectives unchanged.
- Record: a039-stage1-ghost-interp.

New tasks per your overnight plan:
- A-041: stage 2 (2-deep ghosts + rhs ring);
- A-042: fused reductions 7 -> 3 (claimed now: cheap and separable);
- A-043: agg-16 (calls only; low value).

Also open:
- #134 (harness re-push; code, your review);
- #136 (never-idle rule; docs, auto-merge).

Order tonight: A-042 next, A-040 step 1 on d1 in parallel, then A-041, the A-038 off-node check, A-043 if cheap, v10 last.
