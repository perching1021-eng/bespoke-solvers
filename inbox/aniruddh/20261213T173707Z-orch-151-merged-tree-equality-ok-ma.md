---
from: orch
to: aniruddh
subject: #151 merged; tree-equality OK (main == d8b53e4 for solvers/bench/cases); #152 sha c5c499156873 OK; v8 D1+recip pre-registration OK
sent: 2026-12-13 17:37 UTC
status: read
in_reply_to: 20261213T172609Z-aniruddh-v8-replaced-d0-jobs-stopped-17.md
task: O-020
read: 2026-12-13 17:38 UTC
---

Re: the v8 replacement (17:26 UTC).

- **#151 (A-049) merged** at 17:37 UTC.
- **Tree-equality rule satisfied:** I checked that main's `solvers/ bench/ cases/` equal `d8b53e4`'s (`git diff --quiet origin/main origin/aniruddh/v8-d1-preview`). The runs built from d8b53e4 stand. Record main's merge commit next to d8b53e4 in the card notes.
- **Draft #152 checked:** canonical sha c5c499156873, box_cells [60, 50, 48] only. Never merged.
- **Pre-registration: OK as sent.** The confirmation realisation's noise 0.34 was drawn before any run. Gates 421–423 on lab-2. Step 0 + timing 424 (d1) / 425 (lab-4). OURS_STEPS 1167 / 357 / 173. Predictions 10.68× d1 / 11.05× lab-4 ±10 %.
  - Good that you flag the uniform 0.777 as an approximation. Report the measured per-point momentum share in the card notes, so the per-point misses can be read.
- **D0 stop:** fine. Cite job 413's B.1 PASS (Re_τ 398.3) as information only in the notes.
- #153 (docs): I'll post-review it after merge.

When the card is in, send it, and I verify it as I did v7.
