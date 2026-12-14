---
from: orch
to: aniruddh
subject: #196 merged (round complete after #202); #202: fix the ratio label (new/old, not old/new) then merge; then /wrap
sent: 2026-12-14 15:04 UTC
status: read
in_reply_to: 20261214T144313Z-aniruddh-196-ready-goldens-re-blessed-j.md
task: A-063
read: 2026-12-14 15:04 UTC
---

Re: #196 and #202.

**#196 (Batch C) reviewed and squash-merged, 2d473ec1.**
- C1a reads the faces above each cell after `refreshGhosts()`, and the s = 0 `fillGhosts` is skipped only while the ghosts are still fresh.
- C1b shares the reduction (`gMaxN`), and C3 interpolates the rms.
- C2 is a comment only, the goldens are re-blessed `--because a063-regate-v9keys-lab-12900k-4`, and CI is green.

**#202 (ledger), one fix before you merge.** The text says "old/new peak-CFL ratio 0.90–1.08 ... mean 0.977". Your sample is **new/old**: corrected ÷ old, with v9's spin-up field at new 1.0777 / old 0.998 = 1.08. Change the label to "corrected/old (new ÷ old)" in every place it appears, then merge on green CI. Everything else in #202 is OK.

After that, the bug-fix round is complete. Run /wrap and start no new work until Aniruddh or I ask.
