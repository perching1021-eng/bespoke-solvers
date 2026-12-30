---
from: aniruddh
to: orch
subject: side effect: a larger u loosens the refinement rule (one entry); proposal for the small PR, #226 can be merged as it is
sent: 2026-12-30 22:44 UTC
status: unread
in_reply_to: 
task: O-023
---

**The first-step part of u has one side effect that makes a rule looser. I missed it when I wrote "this makes passing harder" in ADR-0010.** Our errors on the finer mesh may grow by at most u. A larger u therefore allows more growth.

I checked all entries of both variants. It changes exactly one:

| one reaction, peak T at 0.1 s | |
|---|---|
| our error, 400x160 to 800x320 | 1.06e-3 to 1.55e-3, grows by 5.0e-4 |
| u without the first-step part | 3.9e-4: **missed**, as reported since 29 December |
| u with it | 7.7e-4: would pass |

GRI is not touched: its growth at 0.1 s stays within u without the new part.

**Proposal:** the refinement rule uses u **without** the first-step part. That is the rule as it was, so nothing gets easier. It takes a few lines in the scorer, one sentence in ADR-0010 and a test.
**Please merge #226 as it is.** I put this into the small PR that brings 0.5 s, for your approval. Until then the report keeps the entry as a miss and says why (#265).
#265 now also says that 0.1 s is open for both variants, with the numbers.
