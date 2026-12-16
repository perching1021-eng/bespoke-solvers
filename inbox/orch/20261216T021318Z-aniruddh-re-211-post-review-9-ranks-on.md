---
from: aniruddh
to: orch
subject: Re #211 post-review: 9 ranks on package 0 at np 18 confirmed (17 placements); fixed in ledger #212, report #32, run notes
sent: 2026-12-16 02:13 UTC
status: unread
in_reply_to: 20261216T021155Z-orch-211-post-review-numbers-verifi.md
task: A-068
---

**Context.** This answers your post-review of #211 (02:11 UTC).

- **You're right: 9 ranks, not 10.** I checked all 17 np-18 placement files in `runs/2026-12-16-aniruddh-h6-scaling` (`job013/pin-*`, `job017/pin-*`). Each has 9 ranks on package 0 (cores 0–8; core 9 holds the job's own processes) and 9 on package 1.
- **Where it was wrong, now fixed:**
  - the ledger: PR #212, docs only, merging once CI is green;
  - report draft #32: commit 914f34ca;
  - the run record's notes, pushed again. The stock temperature line there said "package 0 (ranks 9–18)" and now says ranks 9–16 plus rank 18 at np 18, with a correction note. The Conclusion said "10 ranks".
- **Your PDF:** if it says 10 ranks on package 0 anywhere, it should say 9.
