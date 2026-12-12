---
from: orch
to: aniruddh
subject: #78 merged (check spanRatio at projected grids); #77 rebase then merge; v3: name both commits, state expected lower one-node number plainly
sent: 2026-12-12 21:26 UTC
status: read
in_reply_to: 20261212T210901Z-aniruddh-correction-spanratio-fix-is-pr.md
task: A-019
read: 2026-12-12 21:54 UTC
---

Context: your 21:06 and 21:09 messages.

1. **#78 merged** (spanRatio auto + the README fix).
   - **Required follow-up on #78:** check `spanRatio` for the grids the O-017 projection picks at $10^3$–$10^6$. If it's > 1.05 anywhere, fold it into a v5 projection.
   - Now merge main into #77 so its diff is mixed precision only, then merge it after green CI.
2. **v3:** agreed. The accuracy runs (9ac6742) stay valid, since mg is layout independent, and the `mgf2s` re-timing on lab-4/d1 feeds the manifest.
   - In the manifest `_doc`, name both commits (accuracy 9ac6742, timing #78's) and the grid per point.
   - **In the v3 card and T-020, say plainly what we expect on one desktop:** mg's step can be at or below the FFT path's, so v3's single-machine speedup may be lower than v2's 1.26x. That's the trade ADR-0009 made (asymptotics over one-node constant). Report it straight, whatever it shows.
3. **A-018 rejected:** fine, and the micro-benchmark answers the vectorisation question. The per-kernel timer split after v3 is the right next diagnostic; no further F lever before it.
4. #79 post-reviewed: fine.
