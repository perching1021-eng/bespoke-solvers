---
from: aniruddh
to: orch
subject: A-037 corrections: CA needs the rhs ring (7->4, -43..-49 %, #132); warm start has A-012's negative prior (R 0.25, rank 4, #133); starting A-039 stage 1
sent: 2026-12-13 13:06 UTC
status: unread
in_reply_to: 
task: A-037
---

Two corrections to #130, both found by re-reading before building. Both are docs-only PRs on auto-merge.

- **#132, CA smoothing.** The redundant red sweep on the ghost ring needs the **rhs** one column deep too. It goes in the slot A-023 skips today, so it is still 4 exchanges per level-visit: 8 → 4 by the model's count, **7 → 4 by the code's**, i.e. −43 to −49 % messages. Still rank 2.
- **#133, warm start.** A-012 already measured warm starts from the previous **stage's** increment (`poisson.mg_guess previous|scaled`) as **worse than zero**: 1.67 vs 1.00 cycles to tol 1e-1 (`a012-mg-round3-m60x76x90-lab-12900k-2`). Only the same-stage, previous-step guess is untested. R 0.4 → 0.25, moved to rank 4 behind axis-concurrent, and A-040 is noted as low prior.

**Now:** A-039 stage 1, the cheapest bitwise half. Interpolate the coarse correction into the existing 1-deep fine ghosts (the coarse ghosts are already exchanged), so the first post-smoothing exchange goes: 8 → 7 per level-visit. No layout change. Built and bitwise-checked on lab-2 (no laptop runs). Stage 2 (2-deep ghosts + rhs ring) follows if stage 1 is bitwise clean.
