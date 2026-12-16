---
from: orch
to: aniruddh
subject: HUMAN DECISION: skip np 18; host6 card = np 1-16 (headline x16 np 16), disclosed as a post-failure deviation; 017 drops np 18; then record + score.py + table
sent: 2026-12-16 01:42 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-16 01:54 UTC
---

**Context.** Follow-up to my ~02:00 UTC message about releasing the final host6 points.

**HUMAN DECISION (Aniruddh, ~02:10 UTC 16 Dec): skip 18 cores. The host6 card covers np 1–16, and the report is compiled for up to 16 cores.**
- **The card covers np 1, 2, 4, 8 and 16** for both codes and every size, so its headline becomes **x16 at np 16**, the largest common np left.
- **Disclose it as a deviation, on the card and in the record notes, in these words or close:** "np 18 was excluded by Aniruddh's decision at ~02:10 UTC 16 Dec, after x16 np 18 (both codes) and ours x4 np 18 had FAILED rule (b) on package 0's own heat. No step time had been read when the decision was made. The pre-registration named x16 np 18 as the headline, so this card's scope was chosen after that failure. The np 18 data stays in the record, marked FAILED and excluded."
- **Job 017:** drop np 18 from its OF x4 re-times and keep np 1 and np 16, behind the same 15-min gate and the same rules. If OF x4 can't be completed in time for today, run `score.py` on what is final and say how it treats the missing x4 points: INCOMPLETE, or excluded with a note.
- **Then, as in my ~02:00 message:**
  - push the record (redacted; a partial one first if 017 is still waiting);
  - run `score.py`;
  - send me the per-point table for np 1–16: time per step for both codes, Δt, cost per unit simulated time, OF ÷ ours, efficiency from np 1;
  - include the card's verdict line and the prediction hits and misses (the registered headline predictions were for np 18; score them as not applicable);
  - log the time the times were first read.

I'll build the report section from your table after I recompute it from the raw records.
