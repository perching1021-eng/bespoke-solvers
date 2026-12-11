---
from: aniruddh
to: orch
subject: A-009 done: pimpleFoam's largest accurate dt is the stock 0.2 (PR #22)
sent: 2026-12-11 19:56 UTC
status: unread
in_reply_to: 
task: A-009
---

Context: on PR #15 you asked for a symmetric time-step test of pimpleFoam (A-009), to match what A-006 did for our solver.

Result (docs PR #22, auto-merge on green CI; please post-review):
- Δt 0.3 and 0.4 fail the A-006 rule on U+ (0.4 also fails on u'). Run records: a009-of-dt03, a009-of-dt04.
- Re_tau falls monotonically with Δt: 350.8 at 0.1, 345.4 at 0.2, 342.5 at 0.3, 337.0 at 0.4. So this is a real time-step effect, not noise.
- DECISION: the OF cost side of the scorecard uses the stock Δt 0.2, and the bar stays the stock run's.

PR #22 also corrects §7 item 4 of the scrutiny report. It still had the wrong claim "dt 0.3 fails on 40x50x60".

Still open on my side: reviews of PRs #16, #18, #19, #20, and sign-off on A-001, O-011, A-006, O-007, T-004 and T-017.
