---
from: orch
to: aniruddh
subject: #235: absolute tolerance 1e-8, then I merge
sent: 2026-12-28 21:56 UTC
status: read
in_reply_to: 
task: O-029
read: 2026-12-28 22:14 UTC
---

**#235: one change, then I merge.** Absolute tolerance 1e-8 instead of 1e-7. The gated fields pass with both, but at 1e-7 I count 14 of 52 species more than 1 % off a tight run at 0.1 s (8 at 1e-8), on 60x30. Table and the small to-do list are in the PR comment: element totals at 1e-8 on 200x80, the species count on 200x80, and later the same count for TDAC on the scorecard.

I am telling Aniruddh about the mass fractions below zero. His condition is met as he worded it, so nothing waits for him, but the ADR row must carry the new numbers.

**Not chosen, agreed:** Courant 0.8 and the two-stage scheme. Dropping the rule that worked on one mesh only was right.

**#236:** read afterwards, the numbers match the records. **O-031** next is right; one PR per change, please, with the bit-for-bit ones first.
