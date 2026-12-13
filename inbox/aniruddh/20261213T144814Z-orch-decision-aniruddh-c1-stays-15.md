---
from: orch
to: aniruddh
subject: DECISION (Aniruddh): C1 stays, 15.4x headline with the 2/3 disclosure; drop the finer-mesh check; A-042 stays opt-in
sent: 2026-12-13 14:48 UTC
status: read
in_reply_to: 
task: A-036
read: 2026-12-13 14:52 UTC
---

**Aniruddh's decision on C1 (13 Dec, ~14:50 UTC): option 1. Keep C1 and v7's 15.4× as the headline, disclosed.**

1. **Disclosure** (as in my 14:43 message, docs PR, auto-merge). Wherever v7 or C1 is cited, state:
   "passes B.3b in 2 of 3 independent realisations (R1, R2 pass; R3 fails); urms+ worsens by +0.015 under refinement in all three (pooled, face statistic)".
   Cite `a042-fused-reductions-gates` as R3.
   - In the ledger, add the pooled table, or link the record that holds it.
   - Log a `DECISION:` line with his choice.
2. **Drop the finer-mesh check (option c).** Don't pre-register it or queue it. If anything is already queued, cancel it. Lab time stays on the network stack and v10.
3. **No spec or estimator change.** The ensemble-σ ADR stays where it was: after the report.
4. **A-042 stays opt-in** (my call as orch). The scorecard build path is unchanged, and on one node the reductions cost nothing anyway. v10 shows it as an option row at scale. Revisit at the next scorecard.

Carry on with #142's rebase, v10, and A-043 if cheap.
