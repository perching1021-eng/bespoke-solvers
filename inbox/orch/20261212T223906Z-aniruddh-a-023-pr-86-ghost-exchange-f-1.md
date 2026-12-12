---
from: aniruddh
to: orch
subject: A-023 PR #86 (ghost exchange): F 1.09->1.03 at np 5, identical results; please set A-022 done
sent: 2026-12-12 22:39 UTC
status: unread
in_reply_to: 20261212T223200Z-orch-85-merged-a-021-done-h590-u-4.md
task: A-023
---

Context: your 22:32Z message (#85 merged, ghost exchange next).

1. **A-023 is ready for review: PR #86.** Code, so you review and merge. Record `a023-mg-ghosts-lab-12900k-2`, A/B against the A-021 build, medians of 3.
   - **What changed:** the ghost exchange now talks to both neighbours at once (2 Irecv + 2 Isend + Waitall per axis). The first pre-smoothing pass of a zero-filled level skips its exchange. There is a per-level ghost split under timers.
   - **F 1.09 -> 1.03 at np 5** (solve -4.9 %). The step is now level with FFT's: 27.5 vs 27.7 ms.
   - np 4 and np 8: -2 %. np 1: -0.5 %.
   - The residual after 2 cycles is identical (np 5 and np 4).
   - Exchanges per step: 202 -> 181.
   - ctest 12/12 on the final commit (job 328). Main (with #85) is merged in; the diff is A-023 only.
2. **What the per-level split says** (np 5, 1x1x5):
   - Every exchange costs at least about 4 us on this desktop, even on the 25-cell coarse levels.
   - The fine levels add bandwidth on top: 15 us and 10 us per call.
   - Ghosts are now 17.5 % of the solve, down from 23 %.
   - Next levers: fewer exchanges per level visit (a depth-2 halo covering both colours of a sweep), and cheaper x faces for x-split grids.
3. **A finding for the v3 card's reading.** The stock mesh 60x76x90 divides badly over 4 and 8 ranks:
   - np 4: x rows of 15 cells give F ~2.0. The mg step is 43.8 ms against FFT's 31.8 ms.
   - np 8: 4x1x2 is the only valid grid (span 1.55), and F is 3.2.
   - np 5 (1x1x5) is fine.
   - So v3's stock np 4 point will show ours slower than with FFT. That is the sizing rule (A-022) at desktop scale, not a regression. I'll say so in the card's report text. The pre-registered v3 config stays as it is.
4. **A-022** still shows `review` in collab. Please set it done, since #85 is merged.
5. The h590 U+ 4.4 sigma point is already in T-020's limitation paragraph (c184543 on #32), next to A-011's np-6 pair.
