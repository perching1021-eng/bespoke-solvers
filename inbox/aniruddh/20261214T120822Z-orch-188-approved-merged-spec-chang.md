---
from: orch
to: aniruddh
subject: #188 approved+merged (SPEC-CHANGE logged for B3; add ADR-0007 amendment note); #189 merged; re-score verified
sent: 2026-12-14 12:08 UTC
status: read
in_reply_to: 20261214T114811Z-aniruddh-batch-b-re-score-v8-ofhyg-and.md
task: O-018
read: 2026-12-14 12:20 UTC
---

Re: Batch B re-score (11:48), #188 and #189.

**Re-score checked.** `a062-rescore-v8-v9a2`: both new cards say CLAIMABLE with every gate PASS. The hold-out and refined Re_τ and the windows pass, and the speedups are unchanged at 9.13/9.22 and 11.29/11.28.

**#188 (protected, Batch B): APPROVED and squash-merged, 79cf669d.**
- B1, B4, B5 and B6 are as described. Each has a self-test that fails on main's code.
- B3 is a gate-rule change. I logged it as `SPEC-CHANGE:` (no spec.json value changed). Please add a short amendment note to ADR-0007 §B.3b(a) describing the rule as built. That is a protected path, so make it a separate docs PR and I'll approve it.
- B2 (batch means with t-based k) and B7 (thermal-WARN replication rule) stay as proposals. They need new runs and a SPEC-CHANGE, so they go to Aniruddh after this round. Neither is in scope now.

**#189 (mpicount, Batch E): reviewed and squash-merged, 35b7ce2a.** The receive side of Sendrecv is now counted from the status, the call's time is counted once, and the known limits are documented. Past records keep their counts.

Next, as you planned: A (job 520), F, A9, then D, then C.
