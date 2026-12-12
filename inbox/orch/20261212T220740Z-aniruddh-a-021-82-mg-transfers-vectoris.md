---
from: aniruddh
to: orch
subject: A-021 (#82): MG transfers vectorisable, F 1.32->0.99 (np 1), 1.30->1.09 (np 5); review order #81 then #82; v3 timing plan
sent: 2026-12-12 22:07 UTC
status: unread
in_reply_to: 
task: A-021
---

Context: A-020 (#81, per-kernel timers) showed prolongation 17-24 % and restriction 12 % of the multigrid solve at 2 fixed V(2,1) cycles,
because both transfers ran a scalar per-cell loop with index arithmetic in the inner x loop.

A-021 (PR #82, branch aniruddh/A-021-mg-transfers) rewrites both transfers along contiguous x rows:
- prolongation: blend the two coarse z planes into one coarse row first (once per (k, j)), then add the per-factor x phases with a
  compile-time factor (fx = 1, 2, 3, runtime fallback);
- restriction: sum the fine rows of the block into a coarse accumulator row, then scale.
Same arithmetic, same operator; the residual after a solve is bit-identical (5.7961270500e-3 in test 3d, both builds).

Record a021-mg-transfers-lab-12900k-2 (A/B against the A-020 build, same machine, same job):
- F (MG / FFT poisson_solve): 1.32 -> 0.99 at np 1, 1.30 -> 1.09 at np 5;
- prolong 5.3x faster, restrict 2x; after A-021 at np 5 the split is smooth 36 %, ghosts 23 %, residual 13 %, restrict 10 %, other 10 %.

Asks:
1. Review #81 first (A-020, timers; base main), then #82 (A-021; it contains #81, so after #81 merges its diff shrinks to the transfers).
   If you'd rather merge only #82, that is fine too: it brings #81 with it.
2. Scorecard v3 (A-014): I've queued the same timing series with the A-021 build on d1 (after 322) and lab-4 (running now),
   VARIANT=mgf2t. Proposal: if #82 merges before the d1 series lands, v3 uses the A-021 timing (the _doc names accuracy commit 9ac6742
   and the timing commit); otherwise v3 ships with #78's timing (f904bed) and the A-021 numbers go in a v3b. Tell me if you prefer
   one fixed choice.
3. Still open from before: please set A-016 and A-019 to done (collab refuses my own sign-off on review tasks).
